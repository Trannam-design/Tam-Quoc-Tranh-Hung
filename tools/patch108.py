# v1.00 on v0.99 (Nam 2026-12-17 23:27): artboard buttons used whole (picture + baked text + frame), new stat/city icons,
# Nội thành re-laid out: Tổng quan = Triệu tập / Di chuyển / Tấn công; Phát triển: banners with gain on the right,
# Mở mang -> Hạ tầng, "Công trình đặc biệt" tiles, no Xây dựng/Tìm kiếm; Quân sự: Chuyển quân + Tấn công only; no Nhiệm vụ tab.
# Usage: python3 -I patch108.py in.html assets100.json out.html
import sys, json, re
s = open(sys.argv[1], encoding='utf8').read(); R = json.load(open(sys.argv[2]))
def rep(a, b, n=1):
    global s
    c = s.count(a); assert c == n, (a[:90], c); s = s.replace(a, b)
def rep_re(pat, b):
    global s
    m = re.search(pat, s, re.S); assert m, pat[:80]; s = s[:m.start()] + b + s[m.end():]

rep('const TRADE_IC = ', 'const UIP2 = ' + json.dumps(R, separators=(',', ':')) + ';\n'
    "const uB = (k, l) => `<img class=\"ubi\" src=\"${UIP2[k]}\" alt=\"${l}\">`;\n"
    "const cIc = (own) => `<img class=\"gi up\" src=\"${own ? UIP2.i_cityown : UIP2.i_cityfoe}\" alt=\"\">`;\n"
    "const BLD_P = { market: 'b_thiphuong', irrigation: 'b_thuyloi', academy: 'b_hocduong', forge: 'b_loren', barracks: 'b_doanhtrai' };\n"
    'const TRADE_IC = ')
# map: whole tiles (label is in the picture)
rep("[['dgico', 't_uynhiem'], ['lyico', 't_lanhtho'], ['xico', 't_traodoi'], ['dpico', 't_ngoaigiao'], ['apico', 't_tuchoi']].forEach(([id, k]) => { const e = document.getElementById(id); if (e) { e.src = UIP[k]; e.classList.add('uipt'); } });",
    "[['dgico', 't_uynhiem'], ['lyico', 't_lanhtho'], ['xico', 't_traodoi'], ['dpico', 't_ngoaigiao'], ['apico', 't_tuchoi']].forEach(([id, k]) => { const e = document.getElementById(id); if (e) { e.src = UIP2[k]; e.classList.add('uipw'); e.parentElement.classList.add('w'); } });")
rep("b.innerHTML = `<img class=\"uipz\" src=\"${UIP[k]}\" alt=\"\">`;", "b.innerHTML = `<img class=\"uipz\" src=\"${UIP2[k]}\" alt=\"\">`; b.classList.add('w');")
# bottom bar
rep("<button class=\"nb${k === 'city' ? ' on' : ''}\" data-a=\"nt-open\"><img class=\"uipn\" src=\"${UIP.t_noithanh}\" alt=\"\">",
    "<button class=\"nb w${k === 'city' ? ' on' : ''}\" data-a=\"nt-open\" aria-label=\"Nội thành\"><img class=\"uipn\" src=\"${UIP2.t_noithanh}\" alt=\"\">")
rep("const nb = (v, ic, l, badge) => `<button class=\"nb${k === v ? ' on' : ''}\" data-a=\"page\" data-v=\"${v}\">${ic.startsWith('uip:') ? `<img class=\"uipn\" src=\"${UIP[ic.slice(4)]}\" alt=\"\">` : ntIco(ic)}",
    "const nb = (v, ic, l, badge) => `<button class=\"nb${ic.startsWith('uip:') ? ' w' : ''}${k === v ? ' on' : ''}\" data-a=\"page\" data-v=\"${v}\" aria-label=\"${l}\">${ic.startsWith('uip:') ? `<img class=\"uipn\" src=\"${UIP2[ic.slice(4)] || UIP[ic.slice(4)]}\" alt=\"\">` : ntIco(ic)}")
rep("data-a=\"equip\"><img class=\"uipn\" src=\"${UIP.t_trangbi}\" alt=\"\">", "data-a=\"equip\" aria-label=\"Trang bị\"><img class=\"uipn\" src=\"${UIP2.t_trangbi}\" alt=\"\">")
i = s.find('data-a="equip" aria-label'); j = s.rfind('<button class="nb', 0, i); seg = s[j:i]
s = s[:j] + seg.replace('<button class="nb', '<button class="nb w', 1) + s[i:]
# icons
for a, b in [("farm: 'v2_farm'", "farm: 'uip:i_farm'"), ("commerce: 'v2_gold'", "commerce: 'uip:i_gold'"), ("troops: 'v2_troops'", "troops: 'uip:i_troops'"),
             ("wall: 'uip:i_tuong'", "wall: 'uip:i_wall'"), ("infra: 'uip:i_hatang'", "infra: 'uip:i_infra'"), ("train: 'v2_train'", "train: 'uip:i_train'"), ("food: 'v2_food'", "food: 'uip:i_food'")]:
    rep(a, b)
rep("if (m.startsWith('uip:') && typeof UIP !== 'undefined' && UIP[m.slice(4)]) return `<img class=\"gi up ${m.slice(4, 5)} ${cls}\" src=\"${UIP[m.slice(4)]}\" alt=\"\">`;",
    "if (m.startsWith('uip:') && typeof UIP !== 'undefined' && (UIP2[m.slice(4)] || UIP[m.slice(4)])) return `<img class=\"gi up ${m.slice(4, 5)} ${cls}\" src=\"${UIP2[m.slice(4)] || UIP[m.slice(4)]}\" alt=\"\">`;")
rep("${ni('castle')}<b>${esc(D.cities[k].name.vi)}</b>", "${cIc(own)}<b>${esc(D.cities[k].name.vi)}</b>")
# Nội thành tabs: no Nhiệm vụ
rep("const CITY_TABS = [['ov', 'Tổng quan'], ['dev', 'Phát triển'], ['mil', 'Quân sự'], ['task', 'Nhiệm vụ']];", "const CITY_TABS = [['ov', 'Tổng quan'], ['dev', 'Phát triển'], ['mil', 'Quân sự']];")
rep("const tab = A.sheet.tab || 'ov';\n  h += ntTabs(CITY_TABS, tab)", "const tab = A.sheet.tab === 'task' ? 'ov' : A.sheet.tab || 'ov';\n  h += ntTabs(CITY_TABS, tab)")
# Mở mang -> Hạ tầng
rep("dv('infra', `Mở mang <small>→ Cấp ${c.level + 1}</small>`", "dv('infra', `Hạ tầng <small>→ Cấp ${c.level + 1}</small>`")
rep("dv('infra', 'Mở mang <small>tối đa</small>'", "dv('infra', 'Hạ tầng <small>tối đa</small>'")
# Tổng quan actions
rep_re(r"h \+= `<div class=\"acts2 two\"><button class=\"btn2 uab\" data-a=\"assign\".*?Tấn công</button></div>`;",
       "h += `<div class=\"acts3\"><button class=\"ubtn\" data-a=\"call-open\" data-v=\"${key}\" aria-label=\"Triệu tập\">${uB('a_trieutap', 'Triệu tập')}</button><button class=\"ubtn\" data-a=\"move-open\" data-v=\"${key}\" ${first ? '' : 'disabled'} aria-label=\"Di chuyển\">${uB('a_dichuyen', 'Di chuyển')}</button>"
       "<button class=\"ubtn atk\" data-a=\"atk-open\" data-v=\"${key}\" ${first ? '' : 'disabled'} aria-label=\"Tấn công\">${uB('a_tancong', 'Tấn công')}</button></div>`;")
# Phát triển: banners + gain at the right
rep("const GO_ART = { farm: 'khaikhan', commerce: 'mocho', wall: 'suatuong', infra: 'xaydung' };",
    "const GO_ART = { farm: 'khaikhan', commerce: 'mocho', wall: 'suatuong', infra: 'xaydung' };\n"
    "    const go3 = (t, label, on, gp, off) => `<span class=\"go3\"><button class=\"ubtn\" ${on ? `data-a=\"pick\" data-v=\"${key}\" data-t=\"${t}\"` : 'disabled'} aria-label=\"${label}\">${uB('a_' + GO_ART[t], label)}</button><b class=\"gp${off ? ' off' : ''}\">${gp}</b></span>`;")
rep("if (cap && v >= cap) return `<button class=\"go2 full\" disabled>${label}<small>Đã đầy</small></button>`;",
    "if (cap && v >= cap) return go3(t, label, false, 'Đầy', true);")
rep("return `<button class=\"go2 uab\" data-a=\"pick\" data-v=\"${key}\" data-t=\"${t}\" ${r.ok ? '' : 'disabled'}>${uA(GO_ART[t])}<b>${label}</b><small>${r.ok ? esc(String(r.gain).replace(/ (IP|điểm)$/, '')) : esc(r.reason)}</small></button>`;",
    "return r.ok ? go3(t, label, true, esc(String(r.gain).replace(/ (IP|điểm)$/, ''))) : go3(t, label, false, '—', true).replace('<b class=\"gp off\">', `<b class=\"gp off\" title=\"${esc(r.reason)}\">`);")
rep("c.level >= lvMax ? `<button class=\"go2 full\" disabled>Mở mang<small>Tối đa</small></button>` : c.build > 0 ? `<button class=\"go2 full\" disabled>Đang xây<small>còn ${c.build} lượt</small></button>` : go('infra', 'Mở mang', 0, 0)",
    "c.level >= lvMax ? go3('infra', 'Xây dựng', false, 'Tối đa', true) : c.build > 0 ? go3('infra', 'Xây dựng', false, `còn ${c.build} lượt`, true) : go('infra', 'Xây dựng', 0, 0)")
rep("<label class=\"btn2 sm uab\">${uA('bonhiem')}<b>Bổ nhiệm</b><select", "<label class=\"ubtn gvb\">${uB('a_bonhiem', 'Bổ nhiệm')}<select")
rep("h += sec('Công trình', `<div class=\"blds2\">", "h += sec('Công trình đặc biệt', `<div class=\"blds2 b3\">")
rep("const sub = s === 'done' ? '✓ Đã xây' : s === 'wip' ? `còn ${c.bq.turns} lượt` : s === 'can' ? fmt(taskCost(B, { type: 'build', target: k }, c)) : `Cấp ${b.minLevel}`;",
    "const sub = s === 'done' ? '✓ Đã xây' : s === 'wip' ? `còn ${c.bq.turns} lượt` : s === 'can' ? `${gi('gold', 'cc')}${fmt(taskCost(B, { type: 'build', target: k }, c))}` : `Cần cấp ${b.minLevel}`;")
rep("title=\"${esc(b.desc)}\">${ntIco(k)}<span>${esc(b.name)}</span><small>${sub}</small></button>`;",
    "title=\"${esc(b.desc)}\"><span class=\"bp\" style=\"background-image:url(${UIP[BLD_P[k]] || ''})\"></span><span class=\"bn\">${esc(b.name)}</span><small>${sub}</small></button>`;")
rep_re(r"\n    h \+= `<div class=\"acts2 two\"><button class=\"btn2 uab\" data-a=\"pick\" data-v=\"\$\{key\}\" data-t=\"build\".*?Tìm kiếm</b></button></div>`;", "")
# Quân sự
rep("ntRow('food', 'Duy trì quân', `−${fmt(up.gold)} lượng<br>−${fmt(up.food)} lương`, '', 'two')}</div>`\n      + ntBar('train'",
    "ntRow('food', 'Lương thảo', `−${fmt(up.gold)} lượng<br>−${fmt(up.food)} lương`, '', 'two')}</div>`\n      + ntBar('train'")
rep_re(r"h \+= ntSec\('Điều động & tác chiến', ntNeighbours\(key, true\).*?<b>Tấn công</b></button></div>`\);",
       "h += `<div class=\"acts3 two\"><button class=\"ubtn\" data-a=\"pick\" data-v=\"${key}\" data-t=\"transport\" ${first ? '' : 'disabled'} aria-label=\"Chuyển quân\">${uB('a_vanbinh', 'Chuyển quân')}</button><button class=\"ubtn atk\" data-a=\"atk-open\" data-v=\"${key}\" ${first ? '' : 'disabled'} aria-label=\"Tấn công\">${uB('a_tancong', 'Tấn công')}</button></div>`;")
# Quốc sách
rep("<button class=\"btn2 qs-go uab\" data-a=\"tech-go\" data-v=\"${t.id}\" ${chk.ok ? '' : 'disabled'}>${uA('nghiencuu')}<b>Nghiên cứu</b></button>",
    "<button class=\"ubtn qs-go\" data-a=\"tech-go\" data-v=\"${t.id}\" ${chk.ok ? '' : 'disabled'} aria-label=\"Nghiên cứu\">${uB('a_nghiencuu', 'Nghiên cứu')}</button>")

css = r'''
/* ===== v1.00: whole artboard buttons (Nam 2026-12-17 23:27) ===== */
.ubtn { padding: 0 !important; border: 0 !important; background: none !important; box-shadow: none !important; display: block; line-height: 0; min-width: 0; }
.ubtn img.ubi { width: 100%; height: auto; display: block; filter: drop-shadow(0 2px 2px #4a2a1066); }
.ubtn:disabled img.ubi, .ubtn[disabled] img.ubi { filter: grayscale(.9) brightness(.97); opacity: .55; }
.ubtn:not(:disabled):active img.ubi { transform: translateY(1px); filter: brightness(1.1) drop-shadow(0 1px 1px #4a2a1066); }
.acts3 { display: grid; grid-template-columns: 1fr 1fr; gap: 6px 8px; margin-top: 8px; align-items: center; }
.acts3 .ubtn.atk { grid-column: 1 / -1; justify-self: center; width: 64%; }
.acts3.two .ubtn.atk { grid-column: auto; width: 100%; }
body.vpXS .acts3:not(.two) { grid-template-columns: repeat(3, minmax(0, 1fr)); gap: 4px; }
body.vpXS .acts3:not(.two) .ubtn.atk { grid-column: auto; width: 100%; }
.dv .go3 { display: flex; align-items: center; gap: 3px; flex: none; margin-left: 6px; }
.go3 .ubtn { width: 140px; }
.sec2 .dv:has(.go3) { min-height: 46px; }
.dv:has(.go3) .w .top { font-size: 13.5px; }
.dv:has(.go3) .w .top small { font-size: 10.5px; }
.go3 .gp { width: 34px; font: 800 13.5px var(--ui); color: #1d6b1d; text-align: left; white-space: nowrap; }
.go3 .gp.off { color: #8a6a45; font-size: 10.5px; font-weight: 700; white-space: normal; line-height: 1.1; }
.gov2 .ubtn.gvb { position: relative; width: 150px; flex: none; }
.gov2 .ubtn.gvb select { position: absolute; inset: 0; opacity: 0; width: 100%; }
.ubtn.qs-go { width: 80%; margin: 6px auto 0; }
.blds2.b3 { gap: 5px; }
.blds2.b3 .bl2 { padding: 3px 3px 4px; display: flex; flex-direction: column; align-items: center; }
.blds2.b3 .bl2 .bp { display: block; width: 100%; aspect-ratio: 16 / 10; border-radius: 4px; background-size: cover; background-position: center; border: 1px solid #c9a24f; margin-bottom: 3px; }
.blds2.b3 .bl2 .bn { font: 700 12.5px/1.1 var(--serif); color: #3d2a1b; }
.blds2.b3 .bl2 small { display: flex; align-items: center; gap: 2px; justify-content: center; font-size: 11px; }
.blds2.b3 .bl2 small .gi.cc { width: 12px; height: 12px; }
.blds2.b3 .bl2.lock .bp { filter: grayscale(.9); opacity: .6; }
.nt-adjrow > .gi.up { width: 26px; height: 26px; }
@media (max-width: 899px) {
  body:not(.wide) #mapwrap button.w { width: 58px !important; padding: 0 !important; border: 0 !important; background: none !important; box-shadow: none !important; }
  body:not(.wide) #mapwrap button.w img.uipw { width: 58px !important; height: auto !important; border: 0 !important; border-radius: 0 !important; box-shadow: none !important; filter: drop-shadow(0 2px 2px #000a) !important; }
  body:not(.wide) #mapwrap button.w > span { display: none !important; }
  body:not(.wide) #mapwrap .lybtn.w { top: 74px; } 
  body:not(.wide) #mapwrap .zoom button.w { width: 48px !important; height: 48px !important; border: 0 !important; border-radius: 0 !important; background: none !important; box-shadow: none !important; }
  body:not(.wide) #mapwrap .zoom button.w img.uipz { object-fit: contain; filter: drop-shadow(0 2px 2px #000a); }
  .bnav2 .nb.w { background: none !important; border: 0 !important; box-shadow: none !important; padding: 0 !important; display: grid; place-items: center; }
  .bnav2 .nb.w img.uipn { width: auto !important; height: 66px !important; border: 0 !important; border-radius: 0 !important; box-shadow: none !important; filter: drop-shadow(0 2px 2px #000a); }
  .bnav2 .nb.w > span { display: none !important; }
  .bnav2 .nb.w.on img.uipn { filter: drop-shadow(0 0 5px #ffd77a) brightness(1.08); }
}
'''
i = s.rfind('</style>', 0, s.find('window.__TQ_DATA__')); s = s[:i] + css + s[i:]
rep("const GAME_VER = '0.99';", "const GAME_VER = '1.00';")
open(sys.argv[3], 'w', encoding='utf8').write(s); print('ok', len(s))
