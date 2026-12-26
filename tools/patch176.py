#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Nam 2026-12-26: treasures and people can be demanded again and again, also during a truce; being stronger is enough;
each one handed over adds only 1 month of truce.
usage: patch176.py <index.html in> <out> <version, e.g. 1.76>"""
import re
import sys

src, dst, ver = sys.argv[1:4]
s = open(src, encoding='utf-8').read()


def rep(old, new):
    global s
    if s.count(old) != 1:
        sys.exit(f'expected 1, found {s.count(old)}: {old[:110]!r}')
    s = s.replace(old, new)


# ---- numbers and texts
rep('"demandItem":{"name":"Đòi bảo vật","cost":300,"turns":12,"base":0.1,"ratioFrom":1.3,', '"demandItem":{"name":"Đòi bảo vật","cost":300,"turns":1,"base":0.1,"ratioFrom":1,')
rep('Chọn một món họ đang giữ; đổi lại đình chiến. Món càng quý càng khó, cần ta mạnh hơn hẳn', 'Chọn một món họ đang giữ, đòi được nhiều lần, kể cả khi đang hòa hoãn. Món càng quý càng khó, cần ta mạnh hơn họ')
rep('"demandOff":{"name":"Đòi nhân vật","cost":300,"turns":12,"base":0.05,"ratioFrom":1.5,', '"demandOff":{"name":"Đòi nhân vật","cost":300,"turns":1,"base":0.05,"ratioFrom":1,')
rep('hoặc đòi thả tướng ta bị giam; đổi lại đình chiến. Người càng tài càng khó, cần ta mạnh gấp rưỡi', 'hoặc đòi thả tướng ta bị giam; đòi được nhiều lần, kể cả khi đang hòa hoãn. Người càng tài càng khó, cần ta mạnh hơn họ')

# ---- rules: no truce bar, several envoys a month, but the same thing only once a month
rep("const itemFac = (st, k) =>", "const askedNow = (st, by, target) => anyTask(st, y => y.fac === by && y.task?.type === 'diplo' && y.task.target === target);\nconst itemFac = (st, k) =>")
rep("if (anyTask(st, y => y.fac === o.fac && y.task?.type === 'diplo' && parseDiplo(y.task.target).fac === fac)) return fail('Đã có sứ giả đến thế lực này');",
    "if (DEMAND_ONE.has(kind)) { if (askedNow(st, o.fac, t.target)) return fail('Tháng này đã đòi rồi'); }\n"
    "      else if (anyTask(st, y => y.fac === o.fac && y.task?.type === 'diplo' && parseDiplo(y.task.target).fac === fac && !DEMAND_ONE.has(parseDiplo(y.task.target).kind))) return fail('Đã có sứ giả đến thế lực này');")
rep("(['truce', 'truceGold', 'demandGold', 'demandCity'].includes(kind) || DEMAND_ONE.has(kind)) && atPeace", "['truce', 'truceGold', 'demandGold', 'demandCity'].includes(kind) && atPeace")
rep("r.truce = Math.max(r.truce, st.turn + P.turns); r.att = Math.max(-100, r.att + P.okAtt);", "r.truce = Math.max(r.truce, st.turn) + P.turns; r.att = Math.max(-100, r.att + P.okAtt);")
rep("${q.note}; đình chiến ${P.turns} tháng, giao hảo", "${q.note}; đình chiến thêm ${P.turns} tháng, giao hảo")
rep("text: `Phải ${q.got} cho ${f.name} để đình chiến`", "text: `Phải ${q.got} cho ${f.name}`")

# ---- screens
rep("all = demandOpts(fid, kind, env), peace = atPeace(st, st.player, fid);", "all = demandOpts(fid, kind, env), asked = a => askedNow(st, st.player, `${fid}:${kind}:${a}`), first = all.find(x => !asked(x.a));")
rep("const chk = L.length && env ? checkTask(D, st, env.id, { type: 'diplo', target: `${fid}:${kind}:${L[0].a}` }) : { ok: !!env, reason: 'Không còn tướng rảnh' };\n"
    "  const stop = peace ? 'Đang hòa hoãn với họ, chưa thể đòi.' : !chk.ok ? chk.reason + '.' : '';",
    "const chk = first && env ? checkTask(D, st, env.id, { type: 'diplo', target: `${fid}:${kind}:${first.a}` }) : { ok: !!env, reason: 'Không còn tướng rảnh' };\n"
    "  const stop = !chk.ok ? chk.reason + '.' : '';")
rep("${stop ? 'disabled' : ''}`, pc = `<em class=\"dpp${p < 0.1 ? ' lo' : ''}\">${Math.round(p * 100)}%</em>`;",
    "${stop || asked(a) ? 'disabled' : ''}`, pc = asked(a) ? '<em class=\"dpp no\">đã đòi</em>' : `<em class=\"dpp${p < 0.1 ? ' lo' : ''}\">${Math.round(p * 100)}%</em>`;")
rep("lần họ (cần từ ${String(P[kind].ratioFrom).replace('.', ',')}). Tốn", "lần họ (cần mạnh hơn họ). Sứ giả: ${env ? `${esc(D.officers[env.id].n)}, Mị ${stat(D, env.id, 'CHA')}` : 'không còn'}. Tốn")
rep("Họ chịu: đình chiến ${P[kind].turns} tháng, giao hảo ${P[kind].okAtt}.", "Họ chịu: đình chiến thêm ${P[kind].turns} tháng, giao hảo ${P[kind].okAtt}.")
rep("no = atPeace(st, st.player, f.id) ? 'Đang hòa hoãn' : !env ?", "no = !env ?")
rep("ok = rs.some(r => r.ok), r0 = rs[0];", "ok = rs.some(r => r.ok), r1 = rs.find(r => r.ok) || rs[0], r0 = { ...r1, txt: r1.txt.replace('cao nhất ', '') };")
rep("doAssign(env.id, { type: 'diplo', target: v }); draw(); break; }",
    "doAssign(env.id, { type: 'diplo', target: v }); draw(); { const [ff, kd] = v.split(':'); if (DEMAND_ONE.has(kd) && !st.over && bestEnvoy()) dipPick(ff + ':' + kd); } break; }")
rep(".orow.dpr .dpp.lo {", ".orow.dpr .dpp.no { font-size: 13px; color: #6c5434; } .orow.dpr .dpp.lo {")
s, n = re.subn(r"const GAME_VER = '[^']*';", f"const GAME_VER = '{ver}';", s, count=1)
assert n == 1
open(dst, 'w', encoding='utf-8').write(s)
