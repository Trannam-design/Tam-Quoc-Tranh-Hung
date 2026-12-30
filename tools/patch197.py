#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Nam 2026-12-30: the other lords act in diplomacy by themselves: they offer alliances and bring treasures and beauties
(several women at once, by friendship and strength), and small stories with a choice ("Kỳ ngộ") make the game livelier.
Later the same day: men and women without a lord come to try our people ("Cầu minh chủ"); a woman who loses marries the ruler.
usage: patch197.py <index.html in> <out> <version>"""
import os
import re
import sys

src, dst, ver = sys.argv[1:4]
here = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'dat197')
rd = lambda n: open(os.path.join(here, n), encoding='utf-8').read()
s = open(src, encoding='utf-8').read()


def rep(old, new, n=1):
    global s
    if s.count(old) != n:
        sys.exit(f'expected {n}, found {s.count(old)}: {old[:110]!r}')
    s = s.replace(old, new)


# ---- data
rep('"truceGold": {' if '"truceGold": {' in s else '"truceGold":{',
    '"giveItem":{"name":"Tặng bảo vật","cost":0,"desc":"Tặng một món trong bảo khố: món càng quý giao hảo càng tăng"},'
    '"giveOff":{"name":"Tặng mỹ nữ","cost":0,"desc":"Tặng một hoặc nhiều nữ nhân vật chưa chồng: giao hảo tăng theo Mị"},"truceGold":{')

# ---- engine
rep('// ---------- random events ----------', rd('engine.js') + '// ---------- random events ----------')
rep("  coalition(D, st, say);\n  prisonMonth", "  envoyMonth(D, st, say);\n  taleMonth(D, st, say);\n  seekMonth(D, st, say);\n  coalition(D, st, say);\n  prisonMonth")
rep("  const B = D.balance, x = st.offers?.[i];\n  if (!x) return null;\n",
    "  const B = D.balance, x = st.offers?.[i];\n  if (!x) return null;\n"
    "  if (x.kind === 'tale') return taleAnswer(D, st, i, yes ? 0 : TALES[x.tale].opt.length - 1);\n"
    "  if (x.kind === 'seek') { const m = seekMen(D, st, x); return yes && m.length ? seekGo(D, st, i, m[0]) : seekNo(D, st, i); }\n"
    "  if (x.kind === 'present') { st.offers.splice(i, 1); return answerPresent(D, st, x, yes); }\n")
rep("  if (o.kind === 'lend') return askText(D, o);\n",
    "  if (o.kind === 'lend') return askText(D, o);\n  if (o.kind === 'present') return presentText(D, st, o);\n  if (o.kind === 'seek') return `${D.officers[o.oid].n} cầu minh chủ, xin ${o.mode === 'duel' ? 'tỷ võ' : 'đấu trí'}`;\n  if (o.kind === 'tale') return `${TALES[o.tale].t} (${cname(D, o.c)})`;\n")
rep("      if (kind === 'demandCity' && !cedeCandidate(D, st, fac, o.fac))",
    "      if (GIVE_ONE.has(kind)) { const no = giveBar(D, st, o.fac, fac, kind, arg) || (giveArg(kind, arg).w.includes(oid) ? 'Nàng không thể tự làm sứ giả' : null); if (no) return fail(no); return OK; }\n"
    "      if (kind === 'demandCity' && !cedeCandidate(D, st, fac, o.fac))")
rep("      if (DEMAND_ONE.has(kind)) {\n        if (demandBar(",
    "      if (GIVE_ONE.has(kind)) {\n        const g = giveArg(kind, arg);\n"
    "        if (giveBar(D, st, o.fac, fac, kind, arg)) { refund(st, o); msg = `${who}: lễ vật không còn, sứ giả quay về`; break; }\n"
    "        const q = presentTake(D, st, { from: o.fac, w: g.w, it: g.it, byPlayer: 1 }, fac), k = giftsLately(B, st, o.fac, fac);\n"
    "        r.gf = { ...(r.gf || {}), [o.fac]: { t: st.turn, n: k + 1 } };\n"
    "        msg = `${who} đem ${q.got.join(', ')} tặng ${tf.name}: giao hảo +${q.att} (nay ${Math.round(r.att)})`;\n"
    "        other = { fac, text: `${f.name} tặng ${q.got.join(', ')}` };\n        break;\n      }\n"
    "      if (DEMAND_ONE.has(kind)) {\n        if (demandBar(")

# ---- interface
rep("// ---- v1.52 (Nam): Chiêu hiền page:", rd('ui.js') + "// ---- v1.52 (Nam): Chiêu hiền page:")
rep("  if (st.offers[i].kind === 'lend') { st.offers[i].seen = true; return openLendOffer(i); }\n",
    "  if (st.offers[i].kind === 'lend') { st.offers[i].seen = true; return openLendOffer(i); }\n"
    "  if (st.offers[i].kind === 'present') { st.offers[i].seen = true; return openPresent(i); }\n"
    "  if (st.offers[i].kind === 'tale') { st.offers[i].seen = true; return openTale(i); }\n  if (st.offers[i].kind === 'seek') { st.offers[i].seen = true; return openSeek(i); }\n")
# automatic play: gifts are taken unless they tie our hands against the target or a weak neighbour
rep("    const yes = o.kind === 'lend' ?",
    "    if (o.kind === 'tale') { const n = TALES[o.tale].opt.findIndex((q, j) => !taleBar(st, o, j) && (q[3] || 0) * 5 <= me.gold); taleAnswer(D, st, i, Math.max(0, n)); continue; }\n"
    "    const yes = o.kind === 'seek' ? true : o.kind === 'present' ? !o.ask || (o.from !== st.auto.target && ratio < (T.autoRefuseRatio || 1.5)) : o.kind === 'lend' ?")
rep("const DIP_GROUPS = { truce:", "const DIP_GROUPS = { gift: ['gift', 'giveItem', 'giveOff'], truce:")
rep("  const { D, st } = A, B = D.balance, P = B.diplomacy;\n  if (DEMAND_ONE.has(k)) {",
    "  const { D, st } = A, B = D.balance, P = B.diplomacy;\n"
    "  if (GIVE_ONE.has(k)) { const n = k === 'giveItem' ? vaultOf(st, st.player).length : giftWomen(D, st, st.player).filter(o => o.id !== env?.id).length, no = !env ? 'Không còn tướng rảnh' : anyTask(st, y => y.fac === st.player && y.task?.type === 'diplo' && parseDiplo(y.task.target).fac === f.id && !DEMAND_ONE.has(parseDiplo(y.task.target).kind)) ? 'Tháng này đã có sứ giả đến họ' : n ? '' : k === 'giveItem' ? 'Bảo khố trống' : 'Không có ai chưa chồng'; return { ok: !no, reason: no, txt: k === 'giveItem' ? `${n} món` : `tối đa ${womenMax(D, st, st.player, f.id)} người`, p: 1 }; }\n"
    "  if (DEMAND_ONE.has(k)) {")
rep("${btn('Tặng', ['gift'])}", "${btn('Tặng', DIP_GROUPS.gift, 'gift')}")
rep("<b>${grp === 'truce' ? 'Đình chiến' : 'Đòi hỏi'}</b>", "<b>${grp === 'gift' ? 'Tặng' : grp === 'truce' ? 'Đình chiến' : 'Đòi hỏi'}</b>")
rep("data-a=\"${DEMAND_ONE.has(k) ? 'dip-pick' : 'dip'}\"", "data-a=\"${DEMAND_ONE.has(k) ? 'dip-pick' : GIVE_ONE.has(k) ? 'give-pick' : 'dip'}\"")
rep("· ${fmt(dipCost(A.D.balance, st, fid, k))} lượng</small>", "${GIVE_ONE.has(k) ? '' : ` · ${fmt(dipCost(A.D.balance, st, fid, k))} lượng`}</small>")
rep("    case 'dip-pick': dipPick(v); break;",
    "    case 'dip-pick': dipPick(v); break;\n    case 'give-pick': A.gv = null; givePick(v); break;\n"
    "    case 'give-sel': { const g = A.gv; if (!g) break; g.w = g.w.includes(v) ? g.w.filter(x => x !== v) : [...g.w, v]; givePick(g.v); break; }\n"
    "    case 'offer-open': { const o = st.offers?.[+v]; if (o) o.kind === 'tale' ? openTale(+v) : o.kind === 'seek' ? openSeek(+v) : openPresent(+v); break; }\n"
    "    case 'seek-p': { const [i, id] = v.split(':'); A.sk = id; openSeek(+i); break; }\n"
    "    case 'seek-go': { const [i, id] = v.split(':'), x = seekGo(D, st, +i, id); saveGame(st, 'auto'); draw(); if (x?.a) openSeek(0, x); else { closeModal(); showOffers(); } break; }\n"
    "    case 'seek-no': { const x = seekNo(D, st, +v); closeModal(); draw(); if (x) toast(x.msg); showOffers(); break; }\n"
    "    case 'tale': { const [i, n] = v.split(':'), x = taleAnswer(D, st, +i, +n); if (x?.keep) { toast(x.msg); break; } closeModal(); saveGame(st, 'auto'); draw(); if (x) modal(`<div class=\"ribbon\"><b>${esc(TALES[x.tale].t)}</b></div><p class=\"tls\">${esc(x.msg)}</p><div class=\"actions\"><button class=\"endturn\" data-a=\"scene-ok\">Tiếp tục</button></div>`); break; }")
rep("    h += `<div class=\"fc2 offer2\"",
    "    if (['present', 'tale', 'seek'].includes(o.kind)) { h += `<div class=\"fc2 offer2\" style=\"--fcol:${f.color}\"><div class=\"ot\">${o.kind === 'tale' ? 'Kỳ ngộ: ' : o.kind === 'seek' ? '' : `<b>${esc(f.name)}</b> `}${txt}</div><button class=\"btn2 sm red\" data-a=\"offer-open\" data-v=\"${i}\">Xem và trả lời</button></div>`; return; }\n"
    "    h += `<div class=\"fc2 offer2\"")
rep("(arg ? ' ' + (ITEM_BY[arg]?.n || D.officers[arg]?.n || '') : '')", "(arg ? ' ' + String(arg).split('+').map(a => ITEM_BY[a]?.n || D.officers[a]?.n || '').join(', ') : '')")
# style: before the end of the last style block
i = s.rindex('</style>', 0, s.index('<script>window.__TQ_DATA__='))
s = s[:i] + rd('style.css') + s[i:]

s, k = re.subn(r"const GAME_VER = '[^']*';", f"const GAME_VER = '{ver}';", s, count=1)
assert k == 1
open(dst, 'w', encoding='utf-8').write(s)
