// MindLog 베타 · 소식 알림 보내기 (Supabase Edge Function, 이름: push-news, "Verify JWT" 끔)
// 11_news.sql이 소식을 news 표에 넣고 번호(id)만 넘겨 바로 부름. 번호로 소식을 꺼내면서 지우므로 두 번 불려도 한 번만 보냄.
// 비밀 칸은 저녁 알림(push-evening)과 같은 VAPID_PUBLIC_KEY, VAPID_PRIVATE_KEY를 그대로 씀(새로 넣을 것 없음).
import webpush from "npm:web-push@3.6.7";
import { createClient } from "npm:@supabase/supabase-js@2";

const out = (b: unknown) => new Response(JSON.stringify(b), { headers: { "Content-Type": "application/json" } });

Deno.serve(async (req) => {
  if (req.method !== "POST") return out({ ok: true });
  const { id } = await req.json().catch(() => ({}));
  if (typeof id !== "string" || !/^[0-9a-f-]{36}$/.test(id)) return out({ skip: "id" });

  const secret = Deno.env.get("SUPABASE_SERVICE_ROLE_KEY") || JSON.parse(Deno.env.get("SUPABASE_SECRET_KEYS") || "{}").default;
  const admin = createClient(Deno.env.get("SUPABASE_URL")!, secret);
  const { data: n, error } = await admin.from("news").delete().eq("id", id).select("user_id,msg").maybeSingle();
  if (error) return out({ error: error.message });
  if (!n) return out({ sent: 0 });
  const { data: subs } = await admin.from("news_subs").select("endpoint,sub").eq("user_id", n.user_id);

  webpush.setVapidDetails("mailto:comechoi7@gmail.com", Deno.env.get("VAPID_PUBLIC_KEY") || "", Deno.env.get("VAPID_PRIVATE_KEY") || "");
  const gone: string[] = [];
  const r = await Promise.allSettled((subs || []).map((s) =>
    webpush.sendNotification(s.sub, JSON.stringify(n.msg), { TTL: 24 * 3600, urgency: "high" })
      .catch((e: any) => { if (e?.statusCode === 404 || e?.statusCode === 410) gone.push(s.endpoint); throw e; })));
  if (gone.length) await admin.from("news_subs").delete().in("endpoint", gone); // 알림을 끈·지운 기기
  return out({ sent: r.filter((x) => x.status === "fulfilled").length, gone: gone.length });
});
