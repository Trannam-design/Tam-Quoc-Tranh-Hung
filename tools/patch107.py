# v0.99 on v0.95 (Nam 2026-12-17 22:28): ChatGPT v0.97 UI rejected; UI icon pack v1 put into the game,
# officer icons re-centred on the face, Chinese characters removed from the campaign screen.
# Usage: python3 -I patch107.py in.html assets99.json out.html
import sys, json, re
s = open(sys.argv[1], encoding='utf8').read(); R = json.load(open(sys.argv[2]))
def rep(a, b, n=1):
    global s
    c = s.count(a); assert c == n, (a[:80], c); s = s.replace(a, b)

# --- 1) officer icons: replace the 161 recropped ones inside ART_IC
m = re.search(r'const ART_IC = (\{.*?\});\n', s); ic = json.loads(m.group(1))
for k, v in R['ic'].items():
    if k in ic: ic[k] = v
s = s[:m.start(1)] + json.dumps(ic, separators=(',', ':')) + s[m.end(1):]

# --- 2) campaign screen: flags without characters, no "Hán" seal
m = re.search(r'const CC_CARD = (\{.*?\});', s); cards = json.loads(m.group(1)); cards.update(R['card'])
s = s[:m.start(1)] + json.dumps(cards) + s[m.end(1):]
i = s.find('Object.assign(CC_ART, {'); m = re.compile(r"hdr: '(data:[^']+)'").search(s, i)
s = s[:m.start(1)] + R['hdr'] + s[m.end(1):]
rep('<span class="cc-seal">Hán</span>', '')

# --- 3) UI pack pictures
uip = 'const UIP = ' + json.dumps(R['uip'], separators=(',', ':')) + ';\n'
uip += "const uA = (k) => `<i class=\"ua\" style=\"background-image:url(${UIP['a_' + k]})\"></i>`;\n"
rep('const TRADE_IC = ', uip + 'const TRADE_IC = ')
# map buttons
rep("const ap = document.getElementById('apico'); if (ap) ap.src = AUTO_IC; }, 0);",
    "const ap = document.getElementById('apico'); if (ap) ap.src = AUTO_IC;\n"
    "  [['dgico', 't_uynhiem'], ['lyico', 't_lanhtho'], ['xico', 't_traodoi'], ['dpico', 't_ngoaigiao'], ['apico', 't_tuchoi']].forEach(([id, k]) => { const e = document.getElementById(id); if (e) { e.src = UIP[k]; e.classList.add('uipt'); } });\n"
    "  document.querySelectorAll('#mapwrap .zoom button').forEach(b => { const k = { 'zoom-in': 'z_in', 'zoom-out': 'z_out', recenter: 'z_home' }[b.dataset.a]; if (k) b.innerHTML = `<img class=\"uipz\" src=\"${UIP[k]}\" alt=\"\">`; });\n"
    "}, 0);")
# bottom bar + end turn medallion
rep("data-a=\"nt-open\">${ntIco('castle')}<span>Nội thành</span>", "data-a=\"nt-open\"><img class=\"uipn\" src=\"${UIP.t_noithanh}\" alt=\"\"><span>Nội thành</span>")
rep("${nb('tech', 'tech', 'Quốc sách')}", "${nb('tech', 'uip:t_quocsach', 'Quốc sách')}")
rep("const nb = (v, ic, l, badge) => `<button class=\"nb${k === v ? ' on' : ''}\" data-a=\"page\" data-v=\"${v}\">${ntIco(ic)}",
    "const nb = (v, ic, l, badge) => `<button class=\"nb${k === v ? ' on' : ''}\" data-a=\"page\" data-v=\"${v}\">${ic.startsWith('uip:') ? `<img class=\"uipn\" src=\"${UIP[ic.slice(4)]}\" alt=\"\">` : ntIco(ic)}")
i = s.find('data-a="equip">${gi(\'v'); j = s.find('<span>', i)
s = s[:i] + 'data-a="equip"><img class="uipn" src="${UIP.t_trangbi}" alt="">' + s[j:]
rep("`${END_RND}<span>Kết thúc</span>`", "`<img class=\"drgr uipe\" src=\"${UIP.end}\" alt=\"\">`")

# Nội thành (phone, cityFull2) action buttons -> pack banners
rep("<button class=\"btn2\" data-a=\"assign\" data-v=\"${first?.id || ''}\" ${first ? '' : 'disabled'}>${ntIco('assign')}Giao việc</button>",
    "<button class=\"btn2 uab\" data-a=\"assign\" data-v=\"${first?.id || ''}\" ${first ? '' : 'disabled'}>${uA('giaoviec')}<b>Giao việc</b></button>")
rep("<button class=\"btn2\" data-a=\"call-open\" data-v=\"${key}\">${ntIco('call')}Triệu tập</button>",
    "<button class=\"btn2 uab\" data-a=\"call-open\" data-v=\"${key}\">${uA('trieutap')}<b>Triệu tập</b></button>")
rep("<div class=\"acts2 three\"><button class=\"btn2\" data-a=\"move-open\" data-v=\"${key}\" ${first ? '' : 'disabled'}>${ntIco('move')}Di chuyển</button><button class=\"btn2\" data-a=\"pick\" data-v=\"${key}\" data-t=\"transport\" ${first ? '' : 'disabled'}>${ntIco('transport')}Vận binh</button>",
    "<div class=\"acts2 three\"><button class=\"btn2 uab\" data-a=\"move-open\" data-v=\"${key}\" ${first ? '' : 'disabled'}>${uA('dichuyen')}<b>Di chuyển</b></button><button class=\"btn2 uab\" data-a=\"pick\" data-v=\"${key}\" data-t=\"transport\" ${first ? '' : 'disabled'}>${uA('vanbinh')}<b>Vận binh</b></button>")
rep("${ntIco('build')}Xây dựng</button>", "${uA('xaydung')}<b>Xây dựng</b></button>")
rep("${ntIco('search')}Tìm kiếm</button>", "${uA('chieuhien')}<b>Tìm kiếm</b></button>")
rep("<div class=\"acts2 two\"><button class=\"btn2\" data-a=\"pick\" data-v=\"${key}\" data-t=\"build\"", "<div class=\"acts2 two\"><button class=\"btn2 uab\" data-a=\"pick\" data-v=\"${key}\" data-t=\"build\"")
rep("<button class=\"btn2\" data-a=\"pick\" data-v=\"${key}\" data-t=\"search\"", "<button class=\"btn2 uab\" data-a=\"pick\" data-v=\"${key}\" data-t=\"search\"")
rep("<label class=\"btn2 sm\">Bổ nhiệm<select", "<label class=\"btn2 sm uab\">${uA('bonhiem')}<b>Bổ nhiệm</b><select")
# development buttons: banner picture behind label and gain
rep("const go = (t, label, v, cap) => {", "const GO_ART = { farm: 'khaikhan', commerce: 'mocho', wall: 'suatuong', infra: 'xaydung' };\n    const go = (t, label, v, cap) => {")
rep("return `<button class=\"go2\" data-a=\"pick\" data-v=\"${key}\" data-t=\"${t}\" ${r.ok ? '' : 'disabled'}>${label}<small>",
    "return `<button class=\"go2 uab\" data-a=\"pick\" data-v=\"${key}\" data-t=\"${t}\" ${r.ok ? '' : 'disabled'}>${uA(GO_ART[t])}<b>${label}</b><small>")
# row icons for walls and city level, buildings pictures
rep("infra: 'v2_infra',", "infra: 'uip:i_hatang',")
rep("wall: 'v2_wall',", "wall: 'uip:i_tuong',")
rep("market: 't:thuongmai', irrigation: 't:thuyloi', academy: 't:giaohoa', forge: 't:luyensat', barracks: 't:traiphong',",
    "market: 'uip:b_thiphuong', irrigation: 'uip:b_thuyloi', academy: 'uip:b_hocduong', forge: 'uip:b_loren', barracks: 'uip:b_doanhtrai',")
rep("  if (GIC[m]) return `<img class=\"gi ${cls}\" src=\"${GIC[m]}\" alt=\"\">`;",
    "  if (GIC[m]) return `<img class=\"gi ${cls}\" src=\"${GIC[m]}\" alt=\"\">`;\n  if (m.startsWith('uip:') && typeof UIP !== 'undefined' && UIP[m.slice(4)]) return `<img class=\"gi up ${m.slice(4, 5)} ${cls}\" src=\"${UIP[m.slice(4)]}\" alt=\"\">`;")
# Nhiệm vụ tiles and Quốc sách research
rep("${tic('flag', 'assign')}<b>Giao việc</b>", "${PHONE() ? uA('giaoviec') : tic('flag', 'assign')}<b>Giao việc</b>")
rep("${tic('v2_search', 'search')}<b>Tìm kiếm</b>", "${PHONE() ? uA('chieuhien') : tic('v2_search', 'search')}<b>Tìm kiếm</b>")
rep("${tic('call', 'talent')}<b>Chiêu hiền</b>", "${PHONE() ? uA('bonhiem') : tic('call', 'talent')}<b>Chiêu hiền</b>")
rep("<button class=\"btn2 red qs-go\" data-a=\"tech-go\" data-v=\"${t.id}\" ${chk.ok ? '' : 'disabled'}>Nghiên cứu</button>",
    "<button class=\"btn2 qs-go uab\" data-a=\"tech-go\" data-v=\"${t.id}\" ${chk.ok ? '' : 'disabled'}>${uA('nghiencuu')}<b>Nghiên cứu</b></button>")

rep("<button class=\"nt-btn\" data-a=\"move-open\" data-v=\"${key}\" ${first ? '' : 'disabled'}>${ni('move')}<b>Di chuyển</b></button>",
    "<button class=\"nt-btn uab\" data-a=\"move-open\" data-v=\"${key}\" ${first ? '' : 'disabled'}>${PHONE() ? uA('dichuyen') : ni('move')}<b>Di chuyển</b></button>", 2)
rep("data-t=\"transport\" ${first ? '' : 'disabled'}>${ni('transport')}<b>Chuyển quân</b></button>",
    "data-t=\"transport\" ${first ? '' : 'disabled'}>${PHONE() ? uA('vanbinh') : ni('transport')}<b>Chuyển quân</b></button>", 2)
rep("<button class=\"nt-btn\" data-a=\"pick\" data-v=\"${key}\" data-t=\"transport\"", "<button class=\"nt-btn uab\" data-a=\"pick\" data-v=\"${key}\" data-t=\"transport\"", 2)

css = r'''
/* ===== v0.99: UI icon pack v1 (Nam 2026-12-17) ===== */
@media (max-width: 899px) {
  body:not(.wide) #mapwrap .dgbtn, body:not(.wide) #mapwrap .lybtn, body:not(.wide) #mapwrap .mbtn { width: 56px; padding: 2px 2px 3px; border-radius: 9px; }
  body:not(.wide) #mapwrap img.uipt { width: 50px !important; height: 42px !important; object-fit: cover; border-radius: 6px; border: 1px solid #e9c66f; filter: none !important; box-shadow: 0 1px 2px #0008; }
  body:not(.wide) #mapwrap .dgbtn span, body:not(.wide) #mapwrap .lybtn span, body:not(.wide) #mapwrap .mbtn span { font-size: 10px; margin-top: 1px; }
  body:not(.wide) #mapwrap .zoom button { padding: 0 !important; overflow: hidden; }
  body:not(.wide) #mapwrap .zoom button img.uipz { width: 100%; height: 100%; object-fit: cover; display: block; }
  .bnav2 .nb img.uipn { width: 44px; height: 34px; object-fit: cover; border-radius: 5px; border: 1px solid #d9b05a; box-shadow: 0 1px 2px #0008; }
  .bnav2 .end.drg3 img.uipe { width: 108px; height: 108px; bottom: -6px; object-fit: contain; }
  .bnav2 .end.drg3 > span { display: none; }
  /* picture banners: art on the left fading into the parchment, label on the right */
  .uab { position: relative; overflow: hidden; display: flex !important; align-items: center; justify-content: flex-end; gap: 0 !important;
    background: linear-gradient(180deg, #fbefcf, #ecd39b) !important; border: 1.5px solid #b98a3e !important; color: #4a1c0a !important;
    box-shadow: inset 0 1px 0 #fff8, inset 0 0 0 1px #f7e2a8, 0 2px 3px #5a3a1a44 !important; padding: 0 10px 0 0 !important; }
  .uab > .ua { position: absolute; left: 0; top: 0; bottom: 0; width: 64%; background-size: cover; background-position: left center;
    -webkit-mask-image: linear-gradient(90deg, #000 58%, transparent); mask-image: linear-gradient(90deg, #000 58%, transparent); pointer-events: none; }
  .uab > b { position: relative; font: italic 800 17px/1.05 var(--serif); color: #4a1c0a; text-shadow: 0 1px 0 #fff6, 0 0 6px #fbefcf; white-space: nowrap; }
  .uab > small { position: relative; }
  .uab:disabled, .uab[disabled] { filter: grayscale(.85) brightness(.95); opacity: .7; }
  .uab:not(:disabled):active { filter: brightness(1.08); transform: translateY(1px); }
  .acts2 .btn2.uab { height: 46px; }
  .acts2.three .btn2.uab > .ua { width: 58%; }
  .acts2.three .btn2.uab > b { font-size: 15px; }
  .acts2.three .btn2.red { height: 46px; }
  body.vpS .acts2 .btn2.uab, body.vpS .acts2.three .btn2.red { height: 40px; }
  body.vpXS .acts2 .btn2.uab, body.vpXS .acts2.three .btn2.red { height: 36px; }
  /* development buttons keep their size; label + gain over the picture */
  .go2.uab { flex-direction: column; align-items: flex-end; justify-content: center; padding: 0 7px 0 0 !important; min-width: 108px; }
  .go2.uab > .ua { width: 50%; }
  .go2.uab > b { font-size: 14px; }
  .go2.uab > small { color: #1d6b1d; font-weight: 800; text-shadow: 0 0 4px #fbefcf, 0 0 2px #fbefcf; }
  .go2.uab.full > small { color: #7d6444; }
  .gov2 .btn2.uab { width: 116px; height: 40px; }
  .gov2 .btn2.uab > b { font-size: 15px; }
  .gov2 .btn2.uab > .ua { width: 48%; }
  .gov2 .btn2.uab select { position: absolute; inset: 0; opacity: 0; }
  .qs-go.uab { height: 44px; }
  .nt-acts .nt-btn.uab { min-height: 48px; flex-direction: row !important; }
  .nt-acts .nt-btn.uab > .ua { width: 52%; }
  .nt-acts .nt-btn.uab > b { font-size: 14.5px; }
  /* small pictures used as row icons and building tiles */
  .gi.up { object-fit: cover; border-radius: 5px; border: 1px solid #c9a24f; }
  .dv > .gi.up, .r2 > .gi.up { width: 26px; height: 26px; }
  .bl2 .gi.up { width: 100%; height: 34px; border-radius: 4px; margin-bottom: 2px; }
  .bl2.lock .gi.up { filter: grayscale(.9); opacity: .6; }
  /* Nhiệm vụ tiles: banner picture across the tile */
  .nt-tiles.tl2 .nt-tile > .ua { position: absolute; left: 0; top: 0; bottom: 0; width: 72%; background-size: cover; background-position: left center;
    -webkit-mask-image: linear-gradient(90deg, #000 50%, transparent); mask-image: linear-gradient(90deg, #000 50%, transparent); }
  .nt-tiles.tl2 .nt-tile:has(> .ua) { position: relative; overflow: hidden; align-items: flex-end; justify-content: center; text-align: right; padding-right: 10px; }
  .nt-tiles.tl2 .nt-tile:has(> .ua) > b { position: relative; font: italic 800 17px/1.1 var(--serif); color: #4a1c0a; text-shadow: 0 0 6px #fbefcf, 0 1px 0 #fff8; }
  .nt-tiles.tl2 .nt-tile:has(> .ua) > small { position: relative; text-shadow: 0 0 4px #fbefcf; }
  .nt-tiles.tl2 .nt-tile:has(> .ua):disabled { filter: grayscale(.85); opacity: .7; }
}
'''
rep('</style>\n<script>window.__TQ_DATA__', css + '</style>\n<script>window.__TQ_DATA__') if s.count('</style>\n<script>window.__TQ_DATA__') == 1 else None
if css not in s:
    i = s.find('</style>', s.find('v0.95')) if False else s.rfind('</style>', 0, s.find('window.__TQ_DATA__'))
    s = s[:i] + css + s[i:]
rep("const GAME_VER = '0.95';", "const GAME_VER = '0.99';")
open(sys.argv[3], 'w', encoding='utf8').write(s)
print('ok', len(s))
