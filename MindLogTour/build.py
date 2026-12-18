# MindLog 활용 가이드 페이지(index.html)를 data.py의 가상 3년치 기록으로 만든다.
# 고친 뒤: python3 build.py
import data
from data import gR, gP, rec

S = data.stats(data.gen())
Y1, Y2, Y3 = S['years']
pc = lambda r: '–' if r is None else f'{round(r * 100)}%'
N = '①②③④⑤⑥⑦⑧'
mk = lambda i: f'<span class="mk">{N[i]}</span>'

def tops(b):
    if not b: return '범과 없음'
    mx = max(b.values())
    return '·'.join(f"'{k}'" for k, v in b.items() if v == mx) + f' 각 {mx}번' if list(b.values()).count(mx) > 1 else f"'{max(b, key=b.get)}' {mx}번"

def bars(months, hi=None):
    out = []
    for m in months:
        r = m['rate']; h = 0 if r is None else round(r * 100)
        out.append(f'<div class="bar{" on" if m["m"] == hi else ""}"><i style="height:{h}%"></i><b>{pc(r)}</b><s>{m["m"]}</s></div>')
    return '<div class="bars"><em class="half"></em>' + ''.join(out) + '</div>'

M = Y3['months'][10]; PM = Y3['months'][9]
g3 = [gR(Y['won'] / 12) for Y in S['years']]
gs = [gP(sum(Y['self'].values()) / 3) for Y in S['years']]
a3, r3 = rec(g3); as_, rs = rec(gs)
jin = [Y['bum'].get('진심', 0) for Y in S['years']]

intro = f'''
<section id="intro" class="sec">
 <p class="kick">0 · 예시 단원 소개</p>
 <h2>가상 단원 <b>한결</b>의 3년</h2>
 <p>이 안내는 실제 인물이 아닌 <b>가상 단원 한결(가명)</b>이 원기{Y1['wg']}년부터 원기{Y3['wg']}년까지 MindLog에 적었다고 가정한 기록으로 만들었습니다. 법마상전급 단원이고, 숫자는 모두 이 가상 기록에서 앱과 같은 방식으로 계산한 값입니다.</p>
 <table class="tbl"><tr><th></th><th>1년차<br><small>원기{Y1['wg']}</small></th><th>2년차<br><small>원기{Y2['wg']}</small></th><th>3년차<br><small>원기{Y3['wg']}</small></th></tr>
 <tr><td>일기 쓴 날</td><td>{Y1['days']}일</td><td>{Y2['days']}일</td><td>{Y3['days']}일</td></tr>
 <tr><td>정기일기</td><td>{Y1['jg']}편</td><td>{Y2['jg']}편</td><td>{Y3['jg']}편</td></tr>
 <tr><td>유념 50% 넘긴 달</td><td>{Y1['won']}달</td><td>{Y2['won']}달</td><td>{Y3['won']}달</td></tr>
 <tr><td>'진심' 범과</td><td>{jin[0]}번</td><td>{jin[1]}번</td><td>{jin[2]}번</td></tr></table>
 <p class="sub">1년차에는 쓰다 말다 했고, 2년차 중반부터 꾸준해졌으며, 3년차에는 정기일기가 늘었습니다. 이 흐름을 매일 → 매월 → 매년 → 3년 순서로 따라가 봅니다.</p>
</section>'''

daily = f'''
<section id="daily" class="sec c1">
 <p class="kick">1 · 매일</p>
 <h2>하루를 적습니다</h2>
 <p>원기{Y3['wg']}년 11월 12일(목), 한결이 적은 하루입니다. 앱의 <b>매일</b> 화면에서 상시일기를 먼저 적고, 마음이 크게 흔들린 날은 정기일기로 더 깊이 적습니다.</p>
 <div class="scr"><div class="sh">매일 · 상시일기 <small>11월 12일 목요일</small></div>
  <div class="row">{mk(0)}<span>챙긴 순간(유념)</span><b class="num">6</b><span>놓친 순간(무념)</span><b class="num">2</b></div>
  <div class="row">{mk(1)}<span>나의 유무념 · 첨1 <i>말하기 전에 한 번 멈추기</i></span><b class="num">2 · 1</b></div>
  <div class="row"><span class="mk0"></span><span>나의 유무념 · 첨2 <i>아침 좌선</i></span><b class="num">1 · 0</b></div>
  <div class="row">{mk(2)}<span>나의 심계 · <i>편심</i></span><b class="num">0</b></div>
  <div class="row">{mk(3)}<span>계문 범과 · <i>진심</i></span><b class="num">1</b></div>
  <div class="row">{mk(4)}<span>학습 상황 · 염불·좌선 30분 · 경전 연습 20분</span></div>
 </div>
 <ol class="ex">
  <li>{mk(0)}하루를 돌아보며 공부심을 챙긴 순간과 놓친 순간을 <b>번수</b>로 적습니다. 이 두 숫자가 모여 매월의 <b>유념 비율</b>이 됩니다.</li>
  <li>{mk(1)}<b>나의 유무념</b>은 스스로 정한 공부 거리입니다. 앞이 유념, 뒤가 무념 번수입니다. 유념이 한 번 이상인 날수가 월 점검표의 첨 칸으로 이어집니다.</li>
  <li>{mk(2)}<b>나의 심계</b>는 30계문 밖에서 스스로 세운 계입니다. 한결은 '편심'을 세웠고, 이날은 범하지 않아 0입니다.</li>
  <li>{mk(3)}<b>계문 범과</b>는 범한 계문에만 번수를 적습니다. 빈칸은 범과 없음입니다. 이날은 오후 회의에서 성을 낸 일로 '진심' 1번을 적었습니다.</li>
  <li>{mk(4)}<b>학습 상황</b>은 수양·연구 과목의 시간과 예회·입선 참석을 적습니다. 일기장 꾸미기에서 필요한 항목만 붙여 쓸 수 있습니다.</li>
 </ol>
 <p class="tip">한 줄만 적어도 오늘 일기를 쓴 날이 됩니다. 어제 일기까지는 고칠 수 있고, 그 전 날은 '덧붙이기'로 남깁니다.</p>

 <div class="scr"><div class="sh">정기일기 <small>11월 12일</small></div>
  <div class="row col">{mk(0)}<span class="lb">심신작용 처리건</span><p class="txt">오후 회의에서 내가 낸 안이 받아들여지지 않자 얼굴이 굳고 말이 짧아졌다. 회의 뒤에 돌아보니 안이 옳고 그름보다 내 안이 꺾인 것이 서운했던 것이다. 다음 회의에서는 다른 사람 안의 좋은 점부터 하나 찾아 말하기로 했다.</p></div>
  <div class="row col">{mk(1)}<span class="lb">감각감상</span><p class="txt">길가 은행잎이 하룻밤 사이에 다 떨어졌다. 붙들려 해도 때가 되면 놓이는 것을 보며, 내가 붙들고 있는 것들을 생각해 보았다.</p></div>
  <div class="row">{mk(2)}<span>이달의 일기에 내기 · <i>법명을 밝히지 않고</i></span></div>
 </div>
 <ol class="ex">
  <li>{mk(0)}<b>심신작용 처리건</b>은 경계를 만나 마음이 어떻게 작용했고 어떻게 취사했는지를 있는 그대로 적습니다. 상시일기의 '진심' 1번과 같은 일을 깊이 적은 것입니다.</li>
  <li>{mk(1)}<b>감각감상</b>은 보고 들은 일에서 느끼고 깨달은 것을 적습니다.</li>
  <li>{mk(2)}원하면 <b>이달의 일기</b>에 내어 가입한 단원들과 함께 읽습니다. 이름을 밝힐지는 본인이 고르고, 낸 일기는 언제든 거둘 수 있습니다.</li>
 </ol>
 <p class="tip">위의 두 정기일기 글은 이 안내를 위해 지어 쓴 예문입니다.</p>
</section>'''

up = '올라' if M['rate'] > PM['rate'] else '내려'
monthly = f'''
<section id="monthly" class="sec c2">
 <p class="kick">2 · 매월</p>
 <h2>한 달이 점검표가 됩니다</h2>
 <p>11월 한 달 동안 한결은 {M['n']}일 일기를 썼습니다. <b>매월</b> 화면에서 '매일 쓴 일기로 채우기'를 고르면 점검표 칸이 일기 값으로 미리 채워집니다. 따로 적을 것이 없습니다.</p>
 <div class="scr"><div class="sh">매월 · 교화단회 점검 <small>원기{Y3['wg']}년 11월</small></div>
  <div class="row">{mk(0)}<span>유념 비율</span><b class="num">{pc(M['rate'])}</b><small class="muted">유념 {M['yu']} · 무념 {M['mu']} · 지난달 {pc(PM['rate'])}</small></div>
  <div class="row">{mk(1)}<span>가장 잦은 계문</span><b class="num">{tops(M['bum'])}</b></div>
  <div class="row col">{mk(2)}<span class="lb">달마다 유념 비율 (원기{Y3['wg']}년)</span>{bars(Y3['months'], 11)}</div>
  <div class="row col">{mk(3)}<span class="lb">단회 발표 예문</span><p class="txt">11월에는 {M['n']}일 일기를 적었고 유념 비율은 {pc(M['rate'])}로 지난달보다 {up}갔습니다. 가장 자주 적힌 계문은 {tops(M['bum'])}이었습니다. 회의 자리에서 내 안을 고집하는 마음을 한 달 동안 살펴보았습니다.</p></div>
 </div>
 <ol class="ex">
  <li>{mk(0)}한 달 동안 적은 유념·무념 번수를 모아 <b>유념 비율</b>을 냅니다. 지난달과 견주어 올랐는지 내렸는지도 보입니다.</li>
  <li>{mk(1)}가장 자주 적힌 계문입니다. 단장은 이 한 줄을 문답감정의 실마리로 삼습니다.</li>
  <li>{mk(2)}막대마다 한 달입니다. 가운데 점선이 50%입니다. 이 선을 넘은 달의 수가 뒤에서 법위사정 칸으로 이어집니다.</li>
  <li>{mk(3)}교화단회에서 읽을 <b>발표 예문</b>을 만들어 줍니다. 숫자는 일기에서 오고, 마지막 문장처럼 본인의 말을 덧붙여 다듬습니다.</li>
 </ol>
 <p class="tip">제출용 점검표 이미지도 이 화면에서 내려받습니다.</p>
</section>'''

w1 = Y1['bum']
yearly = f'''
<section id="yearly" class="sec c3">
 <p class="kick">3 · 매년</p>
 <h2>한 해가 신분검사로 모입니다</h2>
 <p>1년차인 원기{Y1['wg']}년 말, 한결이 <b>매년</b> 화면에서 신분검사를 하는 모습입니다. 12달 점검표와 한 해 일기가 저절로 모여, 기억이 아니라 기록을 보며 매기게 됩니다.</p>
 <div class="scr"><div class="sh">매년 · 신분검사 <small>원기{Y1['wg']}년</small></div>
  <div class="row col">{mk(0)}<span class="lb">달마다 유념 비율 (원기{Y1['wg']}년)</span>{bars(Y1['months'])}</div>
  <div class="row">{mk(1)}<span>부당등급 · 진심</span><b class="num">일기 범과 {w1.get('진심', 0)}번</b></div>
  <div class="row"><span class="mk0"></span><span>부당등급 · 나태</span><b class="num">일기 범과 {w1.get('나태', 0)}번</b></div>
  <div class="row warn">{mk(2)}<span>진심을 범과가 드문 쪽으로 고름</span><b class="num diff">일기보다 적게 매김</b></div>
  <div class="row">{mk(3)}<span>당연등급 · 신심 {Y1['self']['신심']} · 서원 {Y1['self']['서원']} · 공심 {Y1['self']['공심']}</span><small class="muted">본인이 매김</small></div>
 </div>
 <ol class="ex">
  <li>{mk(0)}1년차는 유념 50%를 넘긴 달이 {Y1['won']}달뿐입니다. 쓰다 말다 한 해가 그대로 드러납니다.</li>
  <li>{mk(1)}부당등급은 한 해 동안 일기에 적힌 <b>범과 횟수</b>를 보고, 일기 기준이 미리 골라져 있습니다. 본인이 눌러 확정합니다.</li>
  <li>{mk(2)}일기에는 진심이 {w1.get('진심', 0)}번 적혔는데 본인이 그보다 드문 쪽을 고르면 <b>'일기보다 적게 매김'</b>이 붙습니다. 틀렸다는 뜻이 아니라 단장과 문답할 거리라는 표시입니다.</li>
  <li>{mk(3)}당연등급(신심·서원·공심 등)은 본인이 매기고, 일기·월 점검표는 근거로 곁에 보입니다.</li>
 </ol>
</section>'''

row = lambda name, basis, gs_, a, r: f'''<tr><td>{name}<br><small>{basis}</small></td>{''.join(f'<td><span class="g">{g}</span></td>' for g in gs_)}<td><span class="g rec">{r}</span><br><small>{a:g}점</small></td></tr>'''
three = f'''
<section id="three" class="sec c4">
 <p class="kick">4 · 3년</p>
 <h2>3년이 기초조사서로 이어집니다</h2>
 <p>3년치 일기, 3년치 월 점검표, 세 번의 신분검사가 <b>교도 법위 기초 조사서</b> 칸 순서로 모입니다. 칸마다 추천 등급이 미리 채워져 있습니다.</p>
 <div class="scr"><div class="sh">3년 · 법위사정 <small>원기{Y1['wg']}~{Y3['wg']}년</small></div>
  <table class="tbl g3"><tr><th>칸 {mk(0)}</th><th>1년차</th><th>2년차</th><th>3년차</th><th>추천 {mk(1)}</th></tr>
  {row('법마상전급 3', '사심 제거, 반수 이상 법의 승', g3, a3, r3)}
  {row('특신급 3', '신심·서원·공심 평균', gs, as_, rs)}</table>
  <div class="row col">{mk(2)}<span class="lb">반영 근거 · 법마상전급 3</span><p class="txt">유념 50%를 넘긴 달: {Y1['won']}/12 → {g3[0]} · {Y2['won']}/12 → {g3[1]} · {Y3['won']}/12 → {g3[2]}<br>세 해를 2 : 3 : 5로 평균(특40·갑30·을20·병10) = {a3:g}점 → 가장 가까운 등급 <b>{r3}</b></p></div>
  <div class="row warn">{mk(3)}<span>본인이 법마상전급 3을 '특'으로 고름</span><b class="num diff">문답·감정 필요</b></div>
 </div>
 <ol class="ex">
  <li>{mk(0)}칸마다 기초조사서 조항과, 그 조항을 무엇으로 보는지가 함께 적혀 있습니다. 법마상전급 3(반수 이상 법의 승)은 유념 50%를 넘긴 달의 비율로 봅니다.</li>
  <li>{mk(1)}<b>추천 등급</b>은 최근 해에 무게를 더 두어 세 해를 평균한 값입니다. 1년차가 '병'이어도 꾸준히 올라온 흐름이 반영되어 '{r3}'가 됩니다.</li>
  <li>{mk(2)}'반영 근거'를 누르면 계산 과정이 펼쳐집니다. 숫자가 어디서 왔는지 단원과 단장이 함께 봅니다.</li>
  <li>{mk(3)}본인이 추천과 다르게 고르면 <b>'문답·감정 필요'</b>로 표시됩니다. 기초조사서의 특·갑·을·병은 단장이 문답한 뒤에 매깁니다.</li>
 </ol>
 <p class="tip">'기초조사서 이미지로 만들기'를 누르면 등급만 남긴 제출용 이미지를 내려받습니다. 연동되지 않는 칸은 출력해서 손으로 적습니다.</p>
</section>'''

start = '''
<section id="start" class="sec end">
 <h2>이제 내 일기로 시작해 봅니다</h2>
 <p>한결의 3년도 하루 한 줄에서 시작했습니다.</p>
 <a class="btn" href="https://comechoi7-crypto.github.io/sik/MindLog_beta/">가입하고 내 일기 적기 ›</a>
 <a class="lnk" href="https://comechoi7-crypto.github.io/sik/MindLogGuide/">사용 안내서 ›</a>
 <a class="lnk" href="../MindLog/">처음 화면으로 ›</a>
 <p class="note">이 안내의 단원·일기·숫자는 모두 가상입니다. 화면 모양은 실제 앱을 줄여 그린 것이라 조금 다를 수 있습니다.<br>문의 : 수위단회사무처 출가교화단과 최광식</p>
</section>'''

CSS = '''
:root{--paper:#F6F3EC;--ink:#1E2421;--sub:#5E625D;--line:#E4DFD3;--sun:#2E6B57;--diff:#B4442C}
*{box-sizing:border-box}body{margin:0;background:var(--paper);color:var(--ink);font:16px/1.75 'Noto Sans KR',sans-serif;word-break:keep-all}
header{max-width:720px;margin:0 auto;padding:40px 22px 8px}
header .k{color:var(--sun);font-weight:800;letter-spacing:.2em;font-size:14px;margin:0}
header h1{font-size:40px;line-height:1.15;margin:.2em 0 .1em;font-weight:800}header h1 small{font-size:18px;color:var(--sub);font-weight:500}
header p{font-family:'Gowun Batang',serif;font-size:20px;margin:.4em 0 0}
nav{position:sticky;top:0;z-index:5;background:var(--paper);border-bottom:1px solid var(--line)}
nav div{max-width:720px;margin:0 auto;padding:10px 16px;display:grid;grid-template-columns:repeat(4,1fr);gap:8px}
nav a{text-align:center;padding:8px 0;border-radius:12px;font-weight:700;text-decoration:none;background:var(--b);color:var(--c);opacity:.55;transition:opacity .2s}
nav a.on,nav a:hover,nav a:focus-visible{opacity:1;outline:2px solid var(--c);outline-offset:-2px}
.c1,nav a[href="#daily"]{--b:#CFE3D8;--c:#1F4E3F}.c2,nav a[href="#monthly"]{--b:#D3DCEE;--c:#2B3F6B}
.c3,nav a[href="#yearly"]{--b:#EEDFC4;--c:#5E4220}.c4,nav a[href="#three"]{--b:#E1D6E6;--c:#432F4E}
main{max-width:720px;margin:0 auto;padding:0 22px 60px}
.sec{padding:36px 0 12px;scroll-margin-top:64px;border-bottom:1px solid var(--line)}
.kick{display:inline-block;margin:0;padding:2px 12px;border-radius:99px;background:var(--b,#e6e1d5);color:var(--c,var(--ink));font-weight:700;font-size:14px}
h2{font-size:26px;margin:.4em 0 .5em}.sub,.muted{color:var(--sub)}small{font-size:13px}
.scr{background:#fff;border:1px solid var(--line);border-radius:18px;overflow:hidden;margin:20px 0 14px;box-shadow:0 2px 10px #0000000d}
.sh{background:var(--b);color:var(--c);font-weight:800;padding:10px 16px}.sh small{font-weight:500;margin-left:8px}
.row{display:flex;flex-wrap:wrap;align-items:center;gap:6px 10px;padding:11px 16px;border-top:1px solid var(--line)}
.row.col{display:block}.row.col .mk{margin-right:6px}.row i{font-style:normal;color:var(--sub)}
.row.warn{background:#FBF1EC}.lb{font-weight:700}.txt{margin:6px 0 0;font-family:'Gowun Batang',serif;font-size:15px;line-height:1.8}
.num{margin-left:auto;font-variant-numeric:tabular-nums}.row .num+span{margin-left:0}.diff{color:var(--diff)}
.mk{display:inline-grid;place-items:center;width:24px;height:24px;border-radius:50%;background:var(--c,var(--sun));color:#fff;font-size:14px;flex:none}
.mk0{width:24px;flex:none}
.ex{list-style:none;padding:0;margin:0}.ex li{position:relative;padding-left:34px;margin:0 0 10px}.ex li .mk{position:absolute;left:0;top:3px}
.tip{background:#ffffffa0;border-left:4px solid var(--c,var(--sun));padding:10px 14px;border-radius:0 10px 10px 0;font-size:15px;color:var(--sub)}
.tbl{width:100%;border-collapse:collapse;margin:16px 0;background:#fff;font-size:15px}
.tbl th,.tbl td{border:1px solid var(--line);padding:8px 6px;text-align:center}.tbl td:first-child{text-align:left}
.scr .tbl{margin:0;border-style:hidden}
.g{display:inline-grid;place-items:center;width:30px;height:30px;border-radius:50%;background:#EDE7F0;font-weight:800}
.g.rec{background:#2B3F6B;color:#fff}
.bars{position:relative;display:grid;grid-template-columns:repeat(12,1fr);gap:4px;height:150px;margin-top:10px;padding-top:6px}
.bars .half{position:absolute;left:0;right:0;bottom:calc(20px + (100% - 6px)*.5);border-top:1.5px dashed var(--diff);font-size:11px;color:var(--diff);font-style:normal;line-height:0}.bars .half::before{content:'50%';position:absolute;left:-2px;top:-8px;background:#fff;padding:0 2px;line-height:1}
.bar{display:flex;flex-direction:column;justify-content:flex-end;align-items:center;height:100%;font-size:10px}
.bar i{display:block;width:100%;background:#AFC1E0;border-radius:4px 4px 0 0;order:2}.bar b{order:1;font-weight:500;color:var(--sub)}
.bar s{order:3;text-decoration:none;height:20px;color:var(--sub)}.bar.on i{background:#2B3F6B}.bar.on b{color:var(--ink);font-weight:800}
.c3 .bar i{background:#D9BE8E}
.end{text-align:center;border:0}.btn{display:block;margin:20px auto 10px;max-width:420px;padding:18px;border-radius:18px;background:#2E6B57;color:#fff;font-weight:800;font-size:18px;text-decoration:none;border:2px solid #C9A548}
.lnk{display:inline-block;margin:6px 10px;color:var(--sun)}.note{color:var(--sub);font-size:14px;margin-top:24px}
@media(max-width:520px){header h1{font-size:32px}h2{font-size:22px}.bar b{font-size:8px}nav a{font-size:14px}}
@media(prefers-reduced-motion:reduce){html{scroll-behavior:auto}}html{scroll-behavior:smooth}
'''

JS = '''
const links=[...document.querySelectorAll('nav a')];
const io=new IntersectionObserver(es=>es.forEach(e=>{if(e.isIntersecting)links.forEach(a=>a.classList.toggle('on',a.hash==='#'+e.target.id))}),{rootMargin:'-45% 0px -50% 0px'});
['daily','monthly','yearly','three'].forEach(id=>io.observe(document.getElementById(id)));
'''

html = f'''<!doctype html>
<html lang="ko"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>MindLog · 활용 가이드 (베타)</title>
<meta name="description" content="가상 단원의 3년치 기록으로 MindLog의 매일·매월·매년·3년 화면을 따라가며 쓰는 법을 봅니다.">
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Gowun+Batang:wght@400;700&family=Noto+Sans+KR:wght@400;500;700;800&display=swap" rel="stylesheet">
<style>{CSS}</style></head><body>
<header><p class="k">출가교화단 · 공부 일기</p><h1>MindLog <small>활용 가이드 (베타)</small></h1><p>가상 단원 한결의 3년을 따라가며<br>화면마다 쓰는 법을 봅니다</p></header>
<nav aria-label="단계"><div><a href="#daily">매일</a><a href="#monthly">매월</a><a href="#yearly">매년</a><a href="#three">3년</a></div></nav>
<main>{intro}{daily}{monthly}{yearly}{three}{start}</main>
<script>{JS}</script></body></html>'''

open('index.html', 'w', encoding='utf-8').write(html)
print('ok', len(html))
