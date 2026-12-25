// MindLog 베타 · 저녁 알림 보내기 (Supabase Edge Function, 이름: push-evening, "Verify JWT" 끔)
// 매일 밤 9시에 6_push.sql의 예약이 부름. 기기마다 하루 한 번, 아래 경우에만 알림 한 건을 보냄:
//   오늘 일기(한 줄·유무념·정기일기 등)를 하나도 안 적었을 때 / 다음 날이 법회 날(내 정보의 법회 요일)·단회 날(달력에서 정한 날)일 때
// 비밀 칸(Edge Function Secrets)에 VAPID_PUBLIC_KEY, VAPID_PRIVATE_KEY 를 넣어야 함(tools/vapid.html에서 만듦).
// GET으로 부르면 공개 열쇠만 돌려줌(앱이 알림을 켤 때 씀).
import webpush from "npm:web-push@3.6.7";
import { createClient } from "npm:@supabase/supabase-js@2";

const HOUR = 21;                       // 한국 시각 몇 시에 보내는지(6_push.sql 예약 시각과 맞춤)
const D0 = Date.UTC(2026, 0, 1);       // 앱의 날짜 번호 0 = 2026년 1월 1일
const PUB = Deno.env.get("VAPID_PUBLIC_KEY") || "", PRIV = Deno.env.get("VAPID_PRIVATE_KEY") || "";
const CORS = {
  "Access-Control-Allow-Origin": "https://comechoi7-crypto.github.io",
  "Access-Control-Allow-Headers": "authorization, x-client-info, apikey, content-type",
  "Access-Control-Allow-Methods": "GET, POST, OPTIONS",
};
const out = (b: unknown) => new Response(JSON.stringify(b), { headers: { ...CORS, "Content-Type": "application/json" } });
const iso = (t: number) => new Date(t).toISOString().slice(0, 10);
const parse = (s: unknown) => { try { return typeof s === "string" ? JSON.parse(s) : (s || {}); } catch { return {}; } };

// 한 사람의 알림 문구(없으면 빈 배열 → 보내지 않음)
export function lines(data: any, idx: number, tmIso: string, tmDow: number): string[] {
  const d = parse(data?.["yeongye-diary"]), p = parse(data?.["yeongye-profile"]), o = d.o || {}, a = d.a || {};
  // 오늘 적은 것이 하나라도 있으면 '적음'(앱의 wrote()와 같은 기준): 한 줄·정기일기·유무념·계문·심신작용 등
  const j = o.JG?.[idx] || {}, n = (x: any) => +x || 0;
  const wrote = !!String(j.gyeong || j.al || j.fr || o.L1?.[idx] || "").trim()
    || (o.L1S?.[idx] || []).some((x: any) => String(x?.t || "").trim())
    || Object.values(o.ST?.[idx] || {}).some(Boolean)
    || n(a.yu?.[idx]) + n(a.mu?.[idx]) + (a.bum?.[idx]?.length || 0) + (a.sb?.[idx]?.length || 0)
       + (a.cy?.[idx] || []).reduce((s: number, x: any) => s + n(x), 0) + (a.cm?.[idx] || []).reduce((s: number, x: any) => s + n(x), 0) > 0;
  const yd = p.yd != null && p.yd !== "" ? +p.yd : 0;   // 법회 요일, 기본 일요일(앱과 같음)
  const bh = tmDow === yd, dh = p.dh?.[tmIso.slice(0, 7)] === tmIso;
  const L: string[] = [];
  if (!wrote) L.push("오늘 마음 챙긴 순간을 한 줄 남겨 보세요.");
  if (bh && dh) L.push("내일은 법회 가는 날이자 단회 날이에요.");
  else if (bh) L.push("내일은 법회 가는 날이에요.");
  else if (dh) L.push("내일은 단회 날이에요.");
  return L;
}

Deno.serve(async (req) => {
  if (req.method === "OPTIONS") return new Response("ok", { headers: CORS });
  // 공개 열쇠는 87자 안팎. 짧은 값(43자)은 비공개 열쇠를 잘못 넣은 것이라 내보내지 않음
  if (req.method === "GET") return out({ key: PUB.length > 80 ? PUB : "" });

  // 누가 불러도 밤 9시대에, 기기마다 하루 한 번만 보냄(아래 last_day)
  const kst = Date.now() + 9 * 3600e3, now = new Date(kst);
  if (now.getUTCHours() !== HOUR) return out({ skip: "hour" });
  const today = iso(kst), t0 = Date.UTC(now.getUTCFullYear(), now.getUTCMonth(), now.getUTCDate());
  const idx = Math.round((t0 - D0) / 864e5), tm = t0 + 864e5, tmIso = iso(tm), tmDow = new Date(tm).getUTCDay();

  const secret = Deno.env.get("SUPABASE_SERVICE_ROLE_KEY") || JSON.parse(Deno.env.get("SUPABASE_SECRET_KEYS") || "{}").default;
  const admin = createClient(Deno.env.get("SUPABASE_URL")!, secret);
  // 오늘 아직 처리하지 않은 기기를 '처리함'으로 바꾸면서 가져옴(두 번 불려도 한 번만 보냄)
  const { data: subs, error } = await admin.from("push_subs").update({ last_day: today })
    .or(`last_day.is.null,last_day.lt.${today}`).select("endpoint,user_id,sub");
  if (error) return out({ error: error.message });
  if (!subs?.length) return out({ sent: 0 });

  const ids = [...new Set(subs.map((s) => s.user_id))];
  const { data: rows } = await admin.from("diaries").select("user_id,data").in("user_id", ids);
  const by = new Map((rows || []).map((r) => [r.user_id, lines(r.data, idx, tmIso, tmDow)]));

  webpush.setVapidDetails("mailto:comechoi7@gmail.com", PUB, PRIV);
  let sent = 0; const gone: string[] = [];
  const one = async (s: (typeof subs)[number]) => {
    const L = by.get(s.user_id) ?? lines({}, idx, tmIso, tmDow);
    if (!L.length) return;
    try {
      await webpush.sendNotification(s.sub, JSON.stringify({ title: "교화단 MindLog", body: L.join("\n") }), { TTL: 3 * 3600 });
      sent++;
    } catch (e: any) { if (e?.statusCode === 404 || e?.statusCode === 410) gone.push(s.endpoint); } // 알림을 끈·지운 기기
  };
  for (let i = 0; i < subs.length; i += 50) await Promise.all(subs.slice(i, i + 50).map(one)); // 50곳씩 한꺼번에
  if (gone.length) await admin.from("push_subs").delete().in("endpoint", gone);
  return out({ sent, gone: gone.length });
});
