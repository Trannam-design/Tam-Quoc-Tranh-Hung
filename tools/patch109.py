# v1.01 on v1.00 (Nam 2026-12-18): his new icon/button sheets used whole (picture + baked text + frame).
# Campaign: dragon "Chọn Chiến Dịch" title, scenario banner, 4 difficulty buttons (Nhập môn/Cao thủ/Chiến tướng/Vô song).
# Map top: gold ring around the ruler's portrait, date on the plum-blossom scroll. Frameless Ngân lượng / Lương thảo / research icons.
# Quốc sách: 7 field tiles, Nghiên cứu button (+ grey disabled). Giao việc: 12 task banners, effect and cost under each.
# Thông tin chung: 5 framed city tiles with values below. Công trình đặc biệt: names on one line.
# Usage: python3 -I patch109.py in.html assets101.json out.html
import sys, json, re
s = open(sys.argv[1], encoding='utf8').read(); R = json.load(open(sys.argv[2]))
def rep(a, b, n=1):
    global s
    c = s.count(a); assert c == n, (a[:90], c); s = s.replace(a, b)

# assets
i = s.index('const UIP2 = '); j = s.index('\n', i)
s = s[:j + 1] + 'Object.assign(UIP2, ' + json.dumps(R, separators=(',', ':')) + ');\n' + s[j + 1:]
# frameless resource icons
rep("gold: 'v2_gold', food: 'uip:i_food',", "gold: 'uip:r_gold', food: 'uip:r_food', rp: 'uip:r_rp',")
# difficulty names follow the buttons
for a, b in [('{"name":"Dễ","aiOdds"', '{"name":"Nhập môn","aiOdds"'), ('{"name":"Thường","aiOdds"', '{"name":"Cao thủ","aiOdds"'),
             ('{"name":"Khó","aiOdds"', '{"name":"Chiến tướng","aiOdds"'), ('{"name":"Rất khó","aiOdds"', '{"name":"Vô song","aiOdds"')]:
    rep(a, b)
# campaign screen
rep('<h1 class="cc-title"><span>Chọn chiến dịch</span></h1>', '<h1 class="cc-title cc-ti"><img src="${UIP2.c_title}" alt="Chọn chiến dịch"></h1>')
rep('''<div class="cc-banner"><div class="cc-bt"><b>${esc(S.name.vi)}</b><small>Khởi đầu · Tháng ${S.start.month}, năm ${S.start.year}</small></div><span class="cc-count"><b>${rows.length}</b> thế lực</span><img class="cc-laurel" src="${CC_ART.laurel}" alt=""></div>''',
    '''<div class="cc-sb"><div class="cc-sbi">${A.newScen === 'S190' ? `<img src="${UIP2.c_scen}" alt="${esc(S.name.vi)}">` : `<img src="${UIP2.c_scen0}" alt=""><b>${esc(S.name.vi)}</b>`}</div><small>Khởi đầu · Tháng ${S.start.month}, năm ${S.start.year} · <b>${rows.length}</b> thế lực</small></div>''')
rep('''if (CC_DBTN[k]) return `<button class="cc-dbt''', '''if (UIP2['d_' + k]) return `<button class="cc-dbt d2${k === cur ? ' on' : ''}" data-a="diff" data-v="${k}" aria-pressed="${k === cur}" aria-label="${esc(l.name)}"><img src="${UIP2['d_' + k]}" alt="${esc(l.name)}"></button>`;
      if (CC_DBTN[k]) return `<button class="cc-dbt''')
# map top bar: ring frame + date scroll
rep('''<span class="p">${f.ruler && ruler ? portrait(f.ruler) : ''}</span><b>${esc(ruler?.n || f.name)}</b></button>
    <span class="date2">Năm ${st.year}<small>Tháng ${st.month} · ${SEASON(st.month)} · lượt ${st.turn}</small></span>''',
    '''<span class="rg"><span class="p">${f.ruler && ruler ? portrait(f.ruler) : ''}</span><img class="ring" src="${UIP2.f_ring}" alt=""></span><b>${esc(ruler?.n || f.name)}</b></button>
    <span class="date2 sc" style="background-image:url(${UIP2.f_date})"><span class="y">Năm ${st.year}</span><small>Tháng ${st.month} · ${SEASON(st.month)} · Lượt ${st.turn}</small></span>''')
# Quốc sách
QF = "{ hoc: 'q_hoc', kt: 'q_kinh', lt: 'q_luong', tt: 'q_trung', tc: 'q_tan', pt: 'q_phong', dac: 'q_dac' }"
rep('''<div class="qs-rate">${ntIco('tech')}<span>Tốc độ''', '''<div class="qs-rate">${ntIco('rp')}<span>Tốc độ''')
rep('''return `<button class="${b.id === br ? 'on' : ''}" data-a="tech-br" data-v="${b.id}"><img src="${TECH_IC['f_' + b.id]}" alt=""><span>${esc(b.name)}</span><small>${d}/${l.length}</small></button>`; }).join('')}</div>`;''',
    '''const q = ''' + QF + '''[b.id];
    return q && UIP2[q] ? `<button class="qf${b.id === br ? ' on' : ''}" data-a="tech-br" data-v="${b.id}" aria-label="${esc(b.name)}"><img src="${UIP2[q]}" alt="${esc(b.name)}"><small>${d}/${l.length}</small></button>`
      : `<button class="${b.id === br ? 'on' : ''}" data-a="tech-br" data-v="${b.id}"><img src="${TECH_IC['f_' + b.id]}" alt=""><span>${esc(b.name)}</span><small>${d}/${l.length}</small></button>`; }).join('')}</div>`;''')
rep('''<div class="qs-fields">${T.branches''', '''<div class="qs-fields q7">${T.branches''')
rep('''aria-label="Nghiên cứu">${uB('a_nghiencuu', 'Nghiên cứu')}</button>''', '''aria-label="Nghiên cứu">${chk.ok ? uB('q_go', 'Nghiên cứu') : uB('q_go_d', 'Nghiên cứu')}</button>''')
# Giao việc: whole task banners, effect · cost underneath
rep("const ASG_IC = {", "const ASG_K = { farm: 'k_khaikhan', commerce: 'k_mocho', wall: 'k_daptuong', infra: 'k_xaydung', recruit: 'k_tuyenquan', train: 'k_huanluyen', move: 'k_dichuyen', transport: 'k_vanbinh', diplo: 'k_ngoaigiao', reward: 'k_banthuong', bribe: 'k_muachuoc', persuade: 'k_chieuhien' };\n"
    "const ASG_NM = { build: 'Công trình', search: 'Tìm kiếm' };\n"
    "function tkFace(t, sub, ok) {\n"
    "  const k = ASG_K[t], nm = t === 'transport' ? 'Vận binh' : ASG_NM[t] || TASK[t][1];\n"
    "  return `${k && UIP2[k] ? `<img class=\"tki\" src=\"${UIP2[k]}\" alt=\"${esc(nm)}\">` : `<span class=\"tkf\"><b>${esc(nm)}</b></span>`}<small class=\"tks${ok ? '' : ' no'}\">${sub}</small>`;\n"
    "}\n"
    "const ASG_IC = {")
rep('''if (!r.ok) { row += `<button class="tk off" data-a="asg-no" data-v="${esc(r.reason || 'Chưa làm được')}">${ntIco(ASG_IC[t])}<span><b>${t === 'transport' ? 'Vận binh' : TASK[t][1]}</b><small>${esc(r.reason || 'chưa được')}</small></span></button>`; continue; }''',
    '''if (!r.ok) { row += `<button class="tk k off" data-a="asg-no" data-v="${esc(r.reason || 'Chưa làm được')}">${tkFace(t, esc(r.reason || 'chưa được'), false)}</button>`; continue; }''')
rep('''row += `<button class="tk${A.asg.type === t ? ' on' : ''}" data-a="asg-pick" data-v="${t}">${ntIco(ASG_IC[t])}<span><b>${t === 'transport' ? 'Vận binh' : TASK[t][1]}</b><small>${esc([pv, cost].filter(Boolean).join(' · '))}</small></span></button>`;''',
    '''const sub = [pv ? `<em>${esc(pv)}</em>` : '', /^\\d[\\d.,]*$/.test(cost) ? `${gi('gold', 'cc')}${esc(cost)}` : cost ? `<i>${esc(cost)}</i>` : ''].filter(Boolean).join('<u>·</u>');
      row += `<button class="tk k${A.asg.type === t ? ' on' : ''}" data-a="asg-pick" data-v="${t}">${tkFace(t, sub, true)}</button>`;''')
# Thông tin chung: 5 tiles
rep('''    h += sec('Thông tin chung', row('pop', 'Dân số', `${fmt(c.pop)}${dl(key, 'pop')} <small>/ ${fmt(popCap(B, c))}</small>`)
      + row('troops', 'Quân đội', `${fmt(c.troops)}${dl(key, 'troops')} <small>/ ${fmt(troopCap(B, c))}</small>`)
      + row('stab', 'Trị an', `${c.stability} <em class="${stabD < 0 ? 'dn' : 'up'}">${stabD >= 0 ? '+' : ''}${stabD}/tháng</em>`)
      + row('gov', 'Thái thú', gov ? `${esc(gov.n)} <small>(Chính ${stat(D, c.gov, 'GOV')})</small>` : '—')
      + row('castle', 'Cấp thành', `${c.level} / ${lvMax} <small>(${c.build > 0 ? `đang xây, còn ${c.build} lượt` : CLASS_VI[d.class]})</small>`));''',
    '''    const ct = (k, l, v, sub) => `<div class="ct"><img src="${UIP2['s_' + k]}" alt=""><span class="cl">${l}</span><b>${v}</b><small>${sub}</small></div>`;
    h += sec('Thông tin chung', `<div class="ci5">${ct('pop', 'Dân số', `${fmt(c.pop)}${dl(key, 'pop')}`, `/ ${fmt(popCap(B, c))}`)
      + ct('army', 'Quân đội', `${fmt(c.troops)}${dl(key, 'troops')}`, `/ ${fmt(troopCap(B, c))}`)
      + ct('stab', 'Trị an', c.stability, `<em class="${stabD < 0 ? 'dn' : 'up'}">${stabD >= 0 ? '+' : ''}${stabD}/tháng</em>`)
      + ct('gov', 'Thái thú', gov ? esc(gov.n) : '—', gov ? `Chính ${stat(D, c.gov, 'GOV')}` : '')
      + ct('lvl', 'Cấp thành', `${c.level} / ${lvMax}`, c.build > 0 ? `đang xây ${c.build} lượt` : CLASS_VI[d.class])}</div>`);''')
# version
rep("const GAME_VER = '1.00';", "const GAME_VER = '1.01';")
CSS = r'''
/* ===== v1.01: Nam's icon/button sheets, used whole ===== */
.gi.up.r { object-fit: contain; border: 0; border-radius: 0; background: none; filter: drop-shadow(0 1px 1px #0005); }
/* campaign */
.cc-title.cc-ti { margin: 4px auto 2px; text-align: center; line-height: 0; }
.cc-title.cc-ti img { width: min(86%, 330px); height: auto; filter: drop-shadow(0 2px 3px #0007); }
.cc-sb { margin: 4px 12px 0; text-align: center; }
.cc-sbi { position: relative; line-height: 0; }
.cc-sbi img { width: 100%; height: auto; }
.cc-sbi b { position: absolute; inset: 0 22%; display: grid; place-items: center; font: italic 800 clamp(16px, 5.4vw, 22px)/1 var(--serif); color: #4a0f06; text-shadow: 0 1px 0 #fff3cf; white-space: nowrap; }
.cc-sb > small { display: block; margin-top: 2px; font: 600 12.5px var(--ui); color: #6b4a2a; } .cc-sb > small b { color: #8c1e10; }
.cc-diffs:has(.d2) { align-items: center; gap: 4px 6px; }
.cc-dbt.d2 { filter: brightness(.8) saturate(.8); }
.cc-dbt.d2 img { border-radius: 0; }
.cc-dbt.d2.on { filter: drop-shadow(0 0 4px #ffd27a) drop-shadow(0 0 2px #fff3c4); }
/* map top: ring + date scroll */
.mt2 { height: 64px; }
.mt2 .lord .rg { position: relative; flex: none; width: 58px; height: 52px; display: block; }
.mt2 .lord .rg .p { position: absolute; left: 11%; top: 11.5%; width: 78%; height: 71%; border: 0; border-radius: 50%; box-shadow: none; }
.mt2 .lord .rg .ring { position: absolute; inset: 0; width: 100%; height: 100%; pointer-events: none; filter: drop-shadow(0 1px 2px #0008); }
.mt2 { gap: 5px; } .mt2 .lord { gap: 5px; } .mt2 .lord b { font-size: 17.5px; }
.date2.sc { flex: none; width: 160px; height: 58px; padding: 0; border: 0; border-radius: 0; background: center / 100% 100% no-repeat; position: relative; }
.date2.sc .y { position: absolute; left: 18%; right: 22%; top: 18%; height: 34%; display: grid; place-items: center; font: italic 800 17px/1 var(--serif); color: #5a1208; }
.date2.sc small { position: absolute; left: 15%; right: 19%; top: 55%; height: 26%; display: grid; place-items: center; font: 700 9.4px/1 var(--ui); color: #3d2410; letter-spacing: -.15px; }
@media (max-width: 380px) { .mt2 .lord b { font-size: 15.5px; } .date2.sc { width: 150px; height: 54px; } .date2.sc .y { font-size: 15.5px; } .date2.sc small { font-size: 8.8px; } }
/* Quốc sách fields */
.qs-fields.q7 { gap: 2px; }
.qs-fields.q7 button.qf { padding: 0; border: 0; background: none; box-shadow: none; gap: 0; }
.qs-fields.q7 button.qf img { width: 100%; height: auto; border-radius: 0; box-shadow: none !important; filter: brightness(.82) saturate(.85); }
.qs-fields.q7 button.qf.on img { filter: drop-shadow(0 0 3px #ffcf6a) drop-shadow(0 0 1.5px #fff2bf); }
.qs-fields.q7 button.qf small { font: 700 10.5px var(--ui); color: #6b4a2a; } .qs-fields.q7 button.qf.on small { color: #8c1e10; }
.ubtn.qs-go { width: 66%; }
.qs-rate > .gi.up.r { width: 30px; height: 22px; }
/* Giao việc */
.tk.k { height: auto; padding: 0 !important; border: 0 !important; background: none !important; box-shadow: none !important; display: flex; flex-direction: column; align-items: stretch; gap: 1px; overflow: visible; }
.tk.k .tki { width: 100%; height: auto; display: block; filter: drop-shadow(0 1px 1.5px #4a2a1066); }
.tk.k .tkf { display: grid; place-items: center end; aspect-ratio: 260 / 98; padding-right: 9%; border-radius: 5px; border: 2px solid #d9a845; box-shadow: inset 0 0 0 1px #fff2c2, 0 1px 2px #4a2a1066;
  background: radial-gradient(90% 120% at 30% 40%, #fff8e6, #ecd8ab); }
.tk.k .tkf b { font: italic 800 15px/1 var(--serif); color: #7a1408; text-shadow: 0 1px 0 #fff6da; }
.tk.k .tks { display: flex; align-items: center; justify-content: center; gap: 3px; min-height: 15px; font: 600 11px var(--ui); color: #6b4a2a; white-space: nowrap; overflow: hidden; }
.tk.k .tks em { font-style: normal; font-weight: 700; color: #2f7d1e; } .tk.k .tks i { font-style: normal; } .tk.k .tks u { text-decoration: none; color: #b08a5a; }
.tk.k .tks .gi.cc { width: 13px; height: 11px; }
.tk.k .tks.no { color: #8a6a4a; font-weight: 500; }
.tk.k.on { background: none !important; } .tk.k.on .tki, .tk.k.on .tkf { filter: drop-shadow(0 0 3px #ffcf5a) drop-shadow(0 0 1.5px #fff0b0); }
.tk.k.on .tks { color: #8c1e10; }
.tk.k.off { opacity: 1; filter: none; } .tk.k.off .tki, .tk.k.off .tkf { filter: grayscale(.9); opacity: .5; }
.asg2 .tg { gap: 6px 5px; }
/* Thông tin chung: 5 tiles */
.ci5 { display: grid; grid-template-columns: repeat(5, minmax(0, 1fr)); gap: 4px; padding: 2px 0 1px; text-align: center; }
.ci5 .ct { min-width: 0; display: flex; flex-direction: column; align-items: center; }
.ci5 .ct img { width: 84%; max-width: 64px; height: auto; filter: drop-shadow(0 1px 1px #4a2a1055); }
.ci5 .cl { font: 700 12px/1.15 var(--serif); color: #5a3a1a; margin-top: 1px; }
.ci5 b { font: 800 13.5px/1.15 var(--serif); letter-spacing: -.2px; color: #2e1406; max-width: 100%; white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }
.ci5 b .dl, .ci5 b small, .ci5 b em { display: none; }
.ci5 small { font: 500 10.5px/1.1 var(--ui); color: #7d6444; max-width: 100%; white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }
.ci5 small em { font-style: normal; font-weight: 700; } .ci5 small em.dn { color: #b0301c; } .ci5 small em.up { color: #2f7d1e; }
/* Công trình đặc biệt: one line each */
.blds2.b3 { grid-template-columns: repeat(5, minmax(0, 1fr)); }
.blds2.b3 .bl2 { justify-content: flex-start; min-width: 0; }
.blds2.b3 .bl2 .bn { display: block; width: 100%; height: 15px; font-size: clamp(9.5px, 2.75vw, 12px); line-height: 15px; white-space: nowrap; overflow: hidden; text-overflow: clip; letter-spacing: -.3px; text-align: center; }
.blds2.b3 .bl2 small { height: 14px; line-height: 14px; white-space: nowrap; }
'''
k = s.index('window.__TQ_DATA__'); e = s.rindex('</style>', 0, k)
s = s[:e] + CSS + s[e:]
open(sys.argv[3], 'w', encoding='utf8').write(s); print('ok', len(s))
