// MindLog 베타 · 저녁 알림 보내기 (Supabase Edge Function, 이름: push-evening, "Verify JWT" 끔)
// 23_alarm.sql의 예약이 두 가지로 부름.
// ① 저녁(밤 8·9·10시 가운데 기기가 고른 때, 하루 한 번), 아래 경우에만 알림 한 건:
//   오늘 일기(한 줄·유무념·정기일기 등)를 하나도 안 적었을 때 / 다음 날이 법회 날(내 정보의 법회 요일)·단회 날(달력에서 정한 날)이거나 일정이 있을 때 / 회화 미리 연마의 마감이 내일인데 아직 안 적었을 때(28_yeonma.sql)
// ② {"k":"ev"}: 매시 0·20·30·50분. 고른 만큼(정각·10·30·60분) 뒤에 시작하는 일정(분류 있음)·작업 시간(분류 없음)마다 한 건
// 비밀 칸(Edge Function Secrets)에 VAPID_PUBLIC_KEY, VAPID_PRIVATE_KEY 를 넣어야 함(tools/vapid.html에서 만듦).
// GET으로 부르면 공개 열쇠만 돌려줌(앱이 알림을 켤 때 씀).
import webpush from "npm:web-push@3.6.7";
import { createClient } from "npm:@supabase/supabase-js@2";

const HOURS = [20, 21, 22];            // 저녁 알림을 보내는 한국 시각(23_alarm.sql 예약 시각과 맞춤)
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

// 시간 칸(30분 단위 0~48) → "오전 10:00 ~ 11:00"
const ap = (u: number) => u % 48 < 2 ? "밤" : u < 24 ? "오전" : "오후";
const hm = (u: number) => `${(u >> 1) % 12 || 12}:${u % 2 ? "30" : "00"}`;
export const span = (a: number, b: number) => `${ap(a)} ${hm(a)} ~ ${ap(a) === ap(b) ? "" : ap(b) + " "}${hm(b)}`;
type Ev = { t: string; a: number; b: number; c: string; m: string };
// 그날 일정: 시간 있는 하루 일정은 일과표(PL), 종일·여러 날은 프로필 ev(여러 날은 시작하는 날에만). c는 분류 이름
export function evs(data: any, idx: number, day: string): Ev[] {
  const o = parse(data?.["yeongye-diary"]).o || {}, p = parse(data?.["yeongye-profile"]);
  const cat = (id: any) => (p.cat || []).find((c: any) => c.id === id)?.n || "", s = (x: any) => String(x ?? "").trim();
  const mk = (t: any, x: any): Ev => { const on = x.b > x.a && (!x.d2 || x.d1 === x.d2); return { t: s(t).slice(0, 80), a: on ? +x.a : 0, b: on ? +x.b : 0, c: cat(x.c), m: s(x.m).split("\n")[0].slice(0, 80) }; };
  return [...(o.PL?.[idx] || []).filter((x: any) => x && s(x.p || x.t) && x.b > x.a).map((x: any) => mk(s(x.p) || x.t, x)),
    ...(p.ev || []).filter((x: any) => x?.d1 === day && s(x.t)).map((x: any) => mk(x.t, x))].sort((x, y) => (x.b > x.a ? x.a : -1) - (y.b > y.a ? y.a : -1));
}
// 저녁 알림에 넣을 내일 일정: 종일과 분류 있는 것
export const tomorrow = (L: Ev[]) => L.filter((e) => !(e.b > e.a) || e.c);
// 한 기기에 보낼 일정 알림: now = 한국 시각의 지금(분 단위까지 맞춘 ms)
export function alarms(data: any, sub: { ev: number | null; wk: number | null; hide: boolean }, now: number) {
  const L: any[] = [];
  for (const k of ["ev", "wk"] as const) {
    const lead = sub[k]; if (lead == null) continue;
    const at = now + lead * 6e4, u = Math.round((at % 864e5) / 6e4) / 30; if (!Number.isInteger(u)) continue;
    const day = iso(at), i = Math.floor((at - D0) / 864e5), pre = lead ? (lead === 60 ? "1시간" : lead + "분") + " 뒤" : "";
    evs(data, i, day).filter((e) => e.b > e.a && e.a === u && !!e.c === (k === "ev")).forEach((e, n) => L.push({
      ico: k === "ev" ? "cal" : "clk", tag: `ev-${day}-${u}-${k}${n}`, go: "cal:" + day,
      title: sub.hide ? `${pre || "지금"} 일정이 있습니다` : (pre ? pre + " · " : "") + e.t,
      body: sub.hide ? "" : [[span(e.a, e.b), e.c].filter(Boolean).join(" · "), e.m].filter(Boolean).join("\n") }));
  }
  return L;
}

// 한 사람의 알림 문구(없으면 빈 배열 → 보내지 않음)
export function lines(data: any, idx: number, tmIso: string, tmDow: number, hide = false): string[] {
  const d = parse(data?.["yeongye-diary"]), p = parse(data?.["yeongye-profile"]), o = d.o || {}, a = d.a || {};
  // 오늘 적은 것이 하나라도 있으면 '적음'(앱의 wrote()와 같은 기준): 한 줄·정기일기·유무념·계문·심신작용 등
  const j = o.JG?.[idx] || {}, n = (x: any) => +x || 0;
  const wrote = !!String(j.gyeong || j.al || j.fr || o.L1?.[idx] || "").trim()
    || (o.L1S?.[idx] || []).some((x: any) => String(x?.t || "").trim())
    || Object.values(o.ST?.[idx] || {}).some(Boolean)
    || n(a.yu?.[idx]) + n(a.mu?.[idx]) + (a.bum?.[idx]?.length || 0) + (a.sb?.[idx]?.length || 0)
       + (a.cy?.[idx] || []).reduce((s: number, x: any) => s + n(x), 0) + (a.cm?.[idx] || []).reduce((s: number, x: any) => s + n(x), 0) > 0;
  const yd = p.yd != null && p.yd !== "" ? +p.yd : 0;   // 법회 요일, 기본 일요일(앱과 같음)
  // 단회 날(앱의 dhName과 같음): dh {날짜: 이름}, 예전 것 {달: 날짜}, dhl {달: 단장님이 정한 날짜}
  const m = tmIso.slice(0, 7), dn = p.dh?.[tmIso] ?? (p.dh?.[m] === tmIso || p.dhl?.[m] === tmIso ? "" : null);
  const bh = tmDow === yd, dh = dn != null, nm = (!hide && String(dn || "").trim().slice(0, 10)) || "단회";
  const L: string[] = [];
  if (!wrote) L.push("오늘 마음 챙긴 순간을 한 줄 남겨 보세요.");
  if (bh && dh) L.push(`내일은 법회 가는 날이자 ${nm} 날이에요.`);
  else if (bh) L.push("내일은 법회 가는 날이에요.");
  else if (dh) L.push(`내일은 ${nm} 날이에요.`);
  return L;
}

// 회화 미리 연마: 내일이 마감인데 아직 적지 않은 단원에게 덧붙이는 줄. dan은 내일이 단회 날인지, hide는 알림에 내용을 가린 기기
export const yeonma = (t: { theme: string; dan: boolean } | undefined, L: string[], hide: boolean): string[] => !t ? [] : [
  ...(t.dan && !L.some((x) => x.endsWith(" 날이에요.") && x !== "내일은 법회 가는 날이에요.") ? ["내일은 단회 날이에요."] : []),
  (hide ? "회화 미리 연마" : `회화 주제 ‘${t.theme.replace(/\s+/g, " ").slice(0, 60)}’`) + (t.dan ? "에 한 줄 남겨 보세요." : ", 내일이 마감이에요. 한 줄 남겨 보세요.")];

Deno.serve(async (req) => {
  if (req.method === "OPTIONS") return new Response("ok", { headers: CORS });
  // 공개 열쇠는 87자 안팎. 짧은 값(43자)은 비공개 열쇠를 잘못 넣은 것이라 내보내지 않음
  if (req.method === "GET") return out({ key: PUB.length > 80 ? PUB : "" });

  const body = await req.json().catch(() => ({})), ev = body?.k === "ev";
  const kst = Date.now() + 9 * 3600e3, now = new Date(kst), hour = now.getUTCHours();
  const secret = Deno.env.get("SUPABASE_SERVICE_ROLE_KEY") || JSON.parse(Deno.env.get("SUPABASE_SECRET_KEYS") || "{}").default;
  const admin = createClient(Deno.env.get("SUPABASE_URL")!, secret);
  webpush.setVapidDetails("mailto:comechoi7@gmail.com", PUB, PRIV);

  // 누가 불러도 정한 때에, 같은 때 한 번만 보냄: 아직 처리하지 않은 기기를 '처리함'으로 바꾸면서 가져옴(last_day, last_ev)
  let subs: any[] | null, error: any, make: (s: any, data: any) => any[], ttl: number, near: number[] = [];
  if (ev) {
    const slot = [50, 30, 20, 0].find((m) => m <= now.getUTCMinutes())!;
    if (now.getUTCMinutes() - slot > 5) return out({ skip: "minute" });   // 늦게 불리면 보내지 않음
    const at = Math.floor(kst / 36e5) * 36e5 + slot * 6e4, n = at / 6e4;
    ({ data: subs, error } = await admin.from("push_subs").update({ last_ev: n })
      .or("ev.not.is.null,wk.not.is.null").or(`last_ev.is.null,last_ev.lt.${n}`).select("endpoint,user_id,sub,ev,wk,hide"));
    make = (s, data) => alarms(data, s, at); ttl = 900;
    near = [at, at + 36e5];   // 가장 긴 미리 알림이 1시간이라 볼 날짜는 이 둘뿐
  } else {
    if (!HOURS.includes(hour)) return out({ skip: "hour" });
    const today = iso(kst), t0 = Date.UTC(now.getUTCFullYear(), now.getUTCMonth(), now.getUTCDate());
    const idx = Math.round((t0 - D0) / 864e5), tm = t0 + 864e5, tmIso = iso(tm), tmDow = new Date(tm).getUTCDay();
    ({ data: subs, error } = await admin.from("push_subs").update({ last_day: today })
      .eq("eve", hour).or(`last_day.is.null,last_day.lt.${today}`).select("endpoint,user_id,sub,hide"));
    const { data: due } = await admin.rpc("dan_top_due"), DU = new Map((due || []).map((x: any) => [x.member, x]));   // 읽지 못해도 나머지 알림은 보냄
    make = (s, data) => {
      const L = lines(data, idx, tmIso, tmDow, s.hide); L.push(...yeonma(DU.get(s.user_id) as any, L, s.hide));
      const E = tomorrow(evs(data, idx + 1, tmIso));
      if (!L.length && !E.length) return [];
      const show = s.hide ? [] : E.slice(0, 3).map((e) => `${e.b > e.a ? `${ap(e.a)} ${hm(e.a)}` : "종일"} · ${e.t}`).concat(E.length > 3 ? [`그 밖에 ${E.length - 3}개`] : []);
      return [{ ico: "moon", title: E.length ? `내일 일정 ${E.length}개가 있어요` : "교화단 MindLog", body: [...show, ...L].join("\n") }];
    };
    ttl = 3 * 3600;
  }
  if (error) return out({ error: error.message });
  if (!subs?.length) return out({ sent: 0 });

  // 일정 알림은 해당 날짜의 일정·분류만 받음(35_alarm_data.sql). 실패하거나 저녁 알림이면 일기를 통째로 읽음
  const ids = [...new Set(subs.map((s) => s.user_id))];
  let rows: any[] | null = null;
  if (ev) {
    const r = await admin.rpc("alarm_data", { p_ids: ids, p_idx: near.map((t) => Math.floor((t - D0) / 864e5)), p_days: near.map(iso) });
    if (!r.error) rows = r.data;
  }
  rows ||= (await admin.from("diaries").select("user_id,data").in("user_id", ids)).data;
  const by = new Map((rows || []).map((r) => [r.user_id, r.data]));

  let sent = 0; const gone: string[] = [];
  const one = async (s: any) => {
    for (const msg of make(s, by.get(s.user_id) ?? {})) try {
      await webpush.sendNotification(s.sub, JSON.stringify(msg), { TTL: ttl, urgency: ev ? "high" : "normal" });
      sent++;
    } catch (e: any) { if (e?.statusCode === 404 || e?.statusCode === 410) { gone.push(s.endpoint); return; } } // 알림을 끈·지운 기기
  };
  for (let i = 0; i < subs.length; i += 50) await Promise.all(subs.slice(i, i + 50).map(one)); // 50곳씩 한꺼번에
  if (gone.length) await admin.from("push_subs").delete().in("endpoint", gone);
  return out({ sent, gone: gone.length });
});
