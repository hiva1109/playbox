# 모든 놀이를 나이별로 끝까지 풀어 본다 (여러 창을 동시에). 쓰는 법: python play_all.py 주소 [land|port|phone] [fam] [a0 a1 a2 a3]
# 말소리 파일에 없어서 기기 목소리로 넘어간 문장도 모아 보여 준다.
import sys, asyncio, base64, io, json
from playwright.async_api import async_playwright
URL = sys.argv[1]; SIZE = {"land": (1280, 740), "port": (800, 1220), "phone": (390, 780)}[sys.argv[2] if len(sys.argv) > 2 else "land"]; FAM = "fam" in sys.argv
JOBS = {0: "tap family peek balloon together", 1: "family memory find count sound shadow size sort pattern dots puzzle missing maze mole simon together",
        2: "family memory find count sound shadow size sort pattern dots puzzle missing maze mole simon together", 3: "family memory find count shadow size sort pattern dots puzzle missing maze mole simon"}
AGES = [int(x[1:]) for x in sys.argv if x[:1] == "a" and x[1:].isdigit()]   # a1 처럼 쓰면 그 나이만
if AGES: JOBS = {k: v for k, v in JOBS.items() if k in AGES}
INIT = """window.__spoken = []; window.__src = 0;
if (window.speechSynthesis) { const o = speechSynthesis.speak.bind(speechSynthesis); speechSynthesis.speak = u => { __spoken.push(u.text); o(u); }; }
{ const s = AudioBufferSourceNode.prototype.start; AudioBufferSourceNode.prototype.start = function(...a){ if (this.buffer && this.buffer.duration > .3) __src++; return s.apply(this, a); }; }"""
JS = r"""
async ([g, a]) => {
const W = ms => new Promise(r => setTimeout(r, ms)), $ = i => document.getElementById(i), st = $('stage');
const won = () => $('win').classList.contains('show'), norm = h => h.replace(/fc\d+/g, 'fc');
const ev = (el, t, x, y) => el.dispatchEvent(new PointerEvent(t, {pointerId: 7, clientX: x, clientY: y, bubbles: true, cancelable: true, isPrimary: true, pointerType: 'touch'}));
const mid = el => { const r = el.getBoundingClientRect(); return [r.left + r.width / 2, r.top + r.height / 2]; };
const dragTo = async (el, x, y) => { const [a, b] = mid(el); ev(el, 'pointerdown', a, b); ev(el, 'pointermove', (a + x) / 2, (b + y) / 2); await W(20); ev(el, 'pointermove', x, y); ev(el, 'pointerup', x, y); };
const press = el => { const [x, y] = mid(el); ev(el, 'pointerdown', x, y); ev(el, 'pointerup', x, y); };
/* 말이 끝나야 다음 문제로 가므로, 놀이판이 바뀔 때까지 기다린다 */
const nx = async () => { const h = st.innerHTML; for (let i = 0; i < 90 && !won() && st.innerHTML === h; i++) await W(50); await W(60); };
let over = 0; const see = () => { const r = st.getBoundingClientRect(); over = Math.max(over, Math.round(st.scrollHeight + r.top - innerHeight)); };
const label = re => { const n = (st.querySelector('.turn') && g === 'together' ? st.querySelector('.turn').textContent : $('q').textContent).replace(re, ''); return [...st.querySelectorAll('.pick')].find(x => x.getAttribute('aria-label') === n); };
const brute = async (sel, w) => { for (const b of st.querySelectorAll(sel)) { b.click(); await W(50); if (st.querySelector('.good')) break; } await nx(); };
const T = {
  async tap(){ const fd = $('fd'); for (let i = 0; i < 13; i++) { ev(fd, 'pointerdown', 20 + i * 25, 200); await W(60); } return $('bookBtn').textContent === '1' && 'ok'; },
  async peek(){ for (let i = 0; i < 12; i++) { $('ct').click(); await W(520); } return $('bookBtn').textContent === '1' && 'ok'; },
  async balloon(){ for (let i = 0; i < 60 && $('bookBtn').textContent !== '1'; i++) { const b = [...st.querySelectorAll('.bal')].find(b => { const r = b.getBoundingClientRect(); return r.top < innerHeight - 60; }); if (b) ev(b, 'pointerdown', ...mid(b)); await W(400); } return $('bookBtn').textContent === '1' && 'ok'; },
  async family(){ if ($('toFam')) return 'ok(사진 없음 안내)'; if (a === 0) { for (let i = 0; i < 8; i++) { $('fb').click(); await W(1600); } return $('bookBtn').textContent === '1' && 'ok'; } for (let i = 0; i < 9 && !won(); i++) { see(); label(/(을|를) 찾아요$/).click(); await nx(); } return won(); },
  async together(){ for (let i = 0; i < 30 && !won(); i++) { see(); if ($('bb')) { $('bb').click(); await W(1600); continue; } label(/(을|를) 찾아요$/).click(); await nx(); } return won(); },
  async memory(){ await W(2700); see(); for (let i = 0; i < 30 && !won(); i++) { const cs = [...st.querySelectorAll('.card:not(.done)')]; if (!cs.length) break; const lab = c => c.querySelector('.fr b').textContent, b = cs.slice(1).find(c => lab(c) === lab(cs[0])); cs[0].click(); await W(30); b.click(); await W(100); } await W(700); return won(); },
  async find(){ for (let i = 0; i < 12 && !won(); i++) { see(); const w = label(/(을|를) 찾아요$/), bad = [...st.querySelectorAll('.pick')].find(b => b !== w); if (i === 0) { bad.click(); await W(200); } w.click(); await nx(); } return won(); },
  async count(){ for (let i = 0; i < 12 && !won(); i++) { see(); await brute('.nums button', 1100); } return won(); },
  async sound(){ const M = {'멍멍':'강아지','야옹':'고양이','삐약':'병아리','꿀꿀':'돼지','개굴개굴':'개구리','음매':'소','메에':'양','꽥꽥':'오리','어흥':'사자','크앙':'곰','깡총깡총':'토끼','우끼끼':'원숭이','뿌우':'코끼리','히힝':'말','꼬끼오':'닭','부엉부엉':'부엉이','찍찍':'쥐'};
    for (let i = 0; i < 7 && !won(); i++) { see(); const s = M[st.querySelector('.bubble').textContent.replace('!', '')], ps = [...st.querySelectorAll('.pick')]; if (!i) { ps.find(p => p.getAttribute('aria-label') !== s).click(); await W(100); } ps.find(p => p.getAttribute('aria-label') === s).click(); await nx(); } return won(); },
  async shadow(){ for (let i = 0; i < 12 && !won(); i++) { see(); const n = $('q').textContent.replace(' 그림자는 어디?', ''); [...st.querySelectorAll('.pick')].find(x => x.getAttribute('aria-label') === n + ' 그림자').click(); await nx(); } return won(); },
  async size(){ for (let i = 0; i < 8 && !won(); i++) { see(); const d = $('q').textContent.includes('큰 것'), bs = [...st.querySelectorAll('.pick')].map(b => [b, parseFloat(b.querySelector('span').style.width)]).sort((x, y) => d ? y[1] - x[1] : x[1] - y[1]); for (const [b] of bs) { b.click(); await W(50); } await nx(); } return won(); },
  async pattern(){ for (let i = 0; i < 10 && !won(); i++) { see(); await brute('.pick', 1300); } return won(); },
  async missing(){ for (let i = 0; i < 7 && !won(); i++) { await W({1:4300, 2:3800, 3:3300}[a]); see(); const sh = [...st.querySelectorAll('.grid')[0].querySelectorAll('.pick')].map(p => norm(p.innerHTML)); [...st.querySelectorAll('button.pick')].find(b => !sh.includes(norm(b.innerHTML))).click(); await nx(); } return won(); },
  async sort(){ for (let i = 0; i < 12 && !won(); i++) { see(); const n = st.querySelector('.turn').textContent.replace(/[은는] 어디로\?$/, ''), sh = $('q').textContent.startsWith('모양'), bs = [...st.querySelectorAll('[data-b]')];
      const b = bs.find(x => { const l = x.querySelector('b').textContent; return sh ? n.endsWith(l) : n.startsWith(l.replace(' 것', '')); }); if (i === 0) { await dragTo($('it'), ...mid(bs.find(x => x !== b))); await W(100); } if (i % 2) b.click(); else await dragTo($('it'), ...mid(b)); await nx(); } return won(); },
  async dots(){ for (let r = 0; r < 4 && !won(); r++) { see(); const dz = $('dz'), c = [...st.querySelectorAll('[data-k] .dt')], [x0, y0] = mid(c[0]);
      if (r % 2) for (const q of c) { ev(dz, 'pointerdown', ...mid(q)); ev(dz, 'pointerup', ...mid(q)); await W(20); }
      else { ev(dz, 'pointerdown', x0, y0); for (const q of c.slice(1)) { ev(dz, 'pointermove', ...mid(q)); await W(20); } ev(dz, 'pointerup', ...mid(c[c.length - 1])); } await W(1700); } return won(); },
  async puzzle(){ for (let r = 0; r < 3 && !won(); r++) { for (let n = 0; n < 60; n++) { see(); const bs = [...st.querySelectorAll('.pz button')], cols = Math.round(Math.sqrt(bs.length));
        const p = bs.map(b => { const v = b.querySelector('svg').getAttribute('viewBox').split(' ').map(Number); return Math.round(v[1] / v[3]) * cols + Math.round(v[0] / v[2]); }), i = p.findIndex((x, k) => x !== k); if (i < 0) break; const j = p.indexOf(i);
        if (n % 2) { press(bs[i]); press(st.querySelectorAll('.pz button')[j]); } else await dragTo(bs[i], ...mid(bs[j])); await W(20); } await W(1600); } return won(); },
  async maze(){ let info = []; for (let r = 0; r < 3 && !won(); r++) { see(); const lab = $('info').textContent, mz = $('mz'), W0 = mz.viewBox.baseVal.width - 4, N = W0 / 10, rc = mz.getBoundingClientRect(), u = rc.width / (W0 + 4), at = c => [rc.left + (c % N * 10 + 7) * u, rc.top + (Math.floor(c / N) * 10 + 7) * u];
      const d = [...mz.querySelectorAll('path')].find(p => /[VH]/.test(p.getAttribute('d'))).getAttribute('d'), wall = new Set(); for (const m of d.matchAll(/M(\d+) (\d+)([VH])/g)) wall.add(m[3] + (m[3] === 'V' ? (m[2] / 10) * N + (m[1] / 10 - 1) : (m[2] / 10 - 1) * N + m[1] / 10));
      const nb = c => { const x = c % N, y = Math.floor(c / N), o = []; if (x < N - 1 && !wall.has('V' + c)) o.push(c + 1); if (x > 0 && !wall.has('V' + (c - 1))) o.push(c - 1); if (y < N - 1 && !wall.has('H' + c)) o.push(c + N); if (y > 0 && !wall.has('H' + (c - N))) o.push(c - N); return o; };
      const fr = {0: 0}, q = [0]; while (q.length) { const c = q.shift(); for (const n of nb(c)) if (!(n in fr)) { fr[n] = c; q.push(n); } } const sol = []; for (let c = N * N - 1; c; c = fr[c]) sol.unshift(c);
      ev(mz, 'pointerdown', ...at(0)); for (const c of sol) { ev(mz, 'pointermove', ...at(c)); await W(60); } ev(mz, 'pointerup', ...at(N * N - 1));
      for (let i = 0; i < 80 && $('info').textContent === lab && !won(); i++) await W(100); info.push(N); if ($('info').textContent === lab && !won()) return false; await W(50); } return won() && '크기 ' + info; },
  async mole(){ $('go').click(); const m = $('q').textContent.match(/^(\S+?)만 잡아요/), c = $('q').textContent.match(/^(\S+) 것만/), t0 = Date.now(); see(); while (!won() && Date.now() - t0 < 38000) { for (const h of st.querySelectorAll('.hole.up')) { const l = h.getAttribute('aria-label') || ''; if (c ? l.startsWith(c[1] + ' ') : l === m[1]) h.click(); } await W(120); } return won(); },
  async simon(){ see(); const seq = []; new MutationObserver(l => { for (const m of l) if (m.target.classList.contains('lit') && $('q').textContent.startsWith('잘 보')) seq.push(+m.target.dataset.i); }).observe(st, {subtree: true, attributes: true, attributeFilter: ['class']}); $('go').click();
    for (let r = 0; r < 2; r++) { seq.length = 0; for (let i = 0; i < 80 && !$('q').textContent.startsWith('이제'); i++) await W(100); for (const i of seq.slice()) { st.querySelector(`.pad[data-i="${i}"]`).click(); await W(60); } if (!$('q').textContent.startsWith('맞아요')) return false; await W(1000); }
    for (let i = 0; i < 80 && !$('q').textContent.startsWith('이제'); i++) await W(100); for (let i = 0; i < 6 && !won(); i++) { st.querySelector(`.pad[data-i="${(seq[0] + 1) % 4}"]`).click(); await W(60); } return won(); }
};
$('ag' + a).click(); await W(30); $('gm-' + g).click(); await W(250); const r = await T[g](); await W(200);
return {r, over, wide: document.documentElement.scrollWidth - innerWidth, spoken: [...new Set(window.__spoken)], clips: window.__src, broken: [...document.images].filter(i => i.complete && !i.naturalWidth).length};
}
"""
def family():
    from PIL import Image, ImageDraw
    out = []
    for i, (n, c) in enumerate([("할아버지", "#8ab"), ("할머니", "#c9a"), ("엄마", "#e96"), ("아빠", "#69c")]):
        im = Image.new("RGB", (360, 360), c); d = ImageDraw.Draw(im); d.ellipse((70, 60, 290, 300), fill="#fdd9b5"); d.ellipse((130, 150, 155, 180), fill="#222"); d.ellipse((205, 150, 230, 180), fill="#222"); d.arc((130, 180, 230, 250), 10, 170, fill="#b33", width=8)
        b = io.BytesIO(); im.save(b, "JPEG"); out.append({"id": f"t{i}", "name": n, "img": "data:image/jpeg;base64," + base64.b64encode(b.getvalue()).decode()})
    return json.dumps(out)
async def main():
    fam, bad, spoken, clips = family() if FAM else None, [], set(), 0
    async with async_playwright() as p:
        b = await p.chromium.launch(args=["--autoplay-policy=no-user-gesture-required"]); sem = asyncio.Semaphore(8)
        async def one(a, g):
            nonlocal clips
            async with sem:
                c = await b.new_context(viewport={"width": SIZE[0], "height": SIZE[1]}, service_workers="block"); await c.add_init_script(INIT)
                if fam: await c.add_init_script(f"localStorage.setItem('playbox-family', {json.dumps(fam)})")
                pg = await c.new_page(); errs = []; pg.on("pageerror", lambda e: errs.append(str(e))); pg.set_default_timeout(120000)
                try:
                    await pg.goto(URL, wait_until="load"); await pg.wait_for_timeout(600); r = await pg.evaluate(JS, [g, a])
                except Exception as e: r = {"r": False, "over": 0, "wide": 0, "spoken": [], "clips": 0, "broken": 0}; errs.append(str(e)[:300])
                await c.close(); spoken.update(r["spoken"]); clips += r["clips"]
                print(f"{a} {g:9} {'통과' if r['r'] else '실패'} {r['r'] if isinstance(r['r'], str) else ''} 말{r['clips']}" + (f" 아래로 {r['over']}px 넘침" if r["over"] > 0 else "") + (f" 옆으로 {r['wide']}px" if r["wide"] > 0 else "") + (f" 깨진 그림 {r['broken']}" if r["broken"] else "") + (f" 오류 {errs}" if errs else ""), flush=True)
                if not r["r"] or errs or r["wide"] > 0 or r["broken"]: bad.append((a, g))
        await asyncio.gather(*(one(a, g) for a, gs in JOBS.items() for g in gs.split()))
        await b.close()
    print("문제 있는 놀이:", bad or "없음"); print("튼 말소리 조각:", clips); print("파일에 없던 말:", sorted(spoken) or "없음")
asyncio.run(main())
