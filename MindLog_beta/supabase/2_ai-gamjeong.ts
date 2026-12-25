// MindLog 베타 · AI 감정 중계 (Supabase Edge Function, 이름: ai-gamjeong)
// 승인된 단원만, 하루 정해진 횟수까지, 교무님 Claude API 열쇠로 감정을 받아 돌려준다.
// 비밀 칸(Edge Function Secrets)에 ANTHROPIC_API_KEY 를 넣어야 함.
import { createClient } from "npm:@supabase/supabase-js@2";

const MODEL = "claude-haiku-5-5"; // 감정이 부족하면 "claude-sonnet-5-5" 로 바꿈
const DAILY = 30;                 // 한 사람 하루 최대 횟수
const MAXLEN = 12000;             // 보내는 글 최대 글자 수

const CORS = {
  "Access-Control-Allow-Origin": "https://comechoi7-crypto.github.io",
  "Access-Control-Allow-Headers": "authorization, x-client-info, apikey, content-type",
  "Access-Control-Allow-Methods": "POST, OPTIONS",
};
const out = (status: number, body: unknown) =>
  new Response(JSON.stringify(body), { status, headers: { ...CORS, "Content-Type": "application/json" } });

Deno.serve(async (req) => {
  if (req.method === "OPTIONS") return new Response("ok", { headers: CORS });
  if (req.method !== "POST") return out(405, { code: "method" });

  // 새 키 방식(SUPABASE_SECRET_KEYS)과 옛 방식(SUPABASE_SERVICE_ROLE_KEY) 모두 지원
  const secret = Deno.env.get("SUPABASE_SERVICE_ROLE_KEY") || JSON.parse(Deno.env.get("SUPABASE_SECRET_KEYS") || "{}").default;
  const admin = createClient(Deno.env.get("SUPABASE_URL")!, secret);
  const jwt = (req.headers.get("Authorization") || "").replace(/^Bearer /, "");
  const { data: u } = await admin.auth.getUser(jwt);
  if (!u?.user) return out(401, { code: "not_granted", message: "로그인이 필요합니다." });

  const { data: m } = await admin.from("members").select("approved").eq("user_id", u.user.id).single();
  if (!m?.approved) return out(403, { code: "not_granted", message: "관리자 승인 뒤에 쓸 수 있습니다." });

  let input = "";
  try { input = String((await req.json()).input || ""); } catch { /* 빈 입력 */ }
  if (!input.trim() || input.length > MAXLEN) return out(400, { code: "bad_input" });

  const day = new Date(Date.now() + 9 * 3600e3).toISOString().slice(0, 10); // 한국 날짜(밤 12시에 새로 셈)
  const { data: ok, error } = await admin.rpc("ai_take", { p_user: u.user.id, p_day: day, p_max: DAILY }); // 20_limits.sql
  if (error) return out(500, { code: "error", message: "횟수를 확인하지 못했습니다." });
  if (!ok) return out(429, { code: "rate_limited", message: "오늘 쓸 수 있는 횟수를 다 썼습니다." });

  const r = await fetch("https://api.anthropic.com/v1/messages", {
    method: "POST",
    headers: {
      "x-api-key": Deno.env.get("ANTHROPIC_API_KEY")!,
      "anthropic-version": "2023-06-01",
      "content-type": "application/json",
    },
    body: JSON.stringify({ model: MODEL, max_tokens: 4000, messages: [{ role: "user", content: input }] }),
  });
  if (!r.ok) return out(502, { code: "upstream", message: "AI 응답을 받지 못했습니다." });
  const j = await r.json();
  let text = (j.content || []).filter((c: { type: string }) => c.type === "text").map((c: { text: string }) => c.text).join("");
  // 모델이 속으로 생각하는 데도 한도를 쓰므로, 그래도 끊기면 알려 줌
  if (j.stop_reason === "max_tokens") text = (text ? text + " … " : "") + "(답이 길어 여기서 끊겼습니다. 다시 눌러 주세요)";
  return out(200, { text });
});
