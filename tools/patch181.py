#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Nam 2026-12-27: every kind of weapon and gear has its own stats and effect; the Thiên Địa Nhân sets strengthen the officer
who wears them; new treasures that are only kept in the vault (bảo khố) and help the whole realm.
data: tools/dat181 (engine.js = kinds and sets, kinds.py = which item is what, treasures.json, icons/ made by mkicons.py)
usage: patch181.py <index.html in> <out> <version, e.g. 1.81>"""
import base64
import json
import re
import sys
from pathlib import Path

src, dst, ver = sys.argv[1:4]
s = open(src, encoding='utf-8').read()
HERE = Path(__file__).parent / 'dat181'
sys.path.insert(0, str(HERE))
from kinds import EXTRA, kind   # noqa: E402


def rep(old, new, n=1):
    global s
    if s.count(old) != n:
        sys.exit(f'expected {n}, found {s.count(old)}: {old[:110]!r}')
    s = s.replace(old, new)


def span(a, b, new):
    """replace from a up to (not including) b"""
    global s
    if s.count(a) != 1:
        sys.exit(f'expected 1, found {s.count(a)}: {a[:110]!r}')
    i = s.index(a); j = s.index(b, i); s = s[:i] + new + s[j:]


# ---- data: items
i = s.index('const ITEMS = ') + len('const ITEMS = ')
items, n = json.JSONDecoder().raw_decode(s[i:])
KT = {t['id']: t for t in json.loads((HERE / 'treasures.json').read_text(encoding='utf-8'))}
for x in items:
    x.pop('e', None); x.pop('h', None)
    if x['id'] in KT:
        t = KT.pop(x['id'])
        x.pop('k', None); x.update({k: v for k, v in t.items() if k != 'id'}, c='k')
        continue
    x['kd'] = kind(x); x.pop('k', None)
    if x['id'] in EXTRA: x['fx'] = EXTRA[x['id']]
new = list(KT.values())
items += [{**t, 'c': 'k', 'o': None} for t in new]
s = s[:i] + json.dumps(items, ensure_ascii=False) + s[i + n:]
i = s.index('const ITEM_IMG = ') + len('const ITEM_IMG = ')
img, n = json.JSONDecoder().raw_decode(s[i:])
for t in new:
    img[t['id']] = 'data:image/webp;base64,' + base64.b64encode((HERE / 'icons' / f"{t['id']}.webp").read_bytes()).decode()
s = s[:i] + json.dumps(img, ensure_ascii=False) + s[i + n:]

# ---- engine: kinds, sets, bonuses
rep("const ITEM_PLUS = [0, 3, 5, 8];\n", '')
rep("const ITEM_ESC = [0, .2, .35, .5];\n", '')
span('const ITEM_SETS = {', 'const isVault = ', (HERE / 'engine.js').read_text(encoding='utf-8'))
rep("let IB = { st: null, v: -1, m: {}, fx: {}, sets: {} };", "let IB = { st: null, v: -1, m: {}, fx: {}, worn: {}, vt: {} };")
rep("for (const x of ITEMS) { const o = x.o && st.officers[x.o]; st.items[x.id] = o && o.st !== 'dead' ? x.o : null; } }",
    "for (const x of ITEMS) { const o = x.o && st.officers[x.o]; st.items[x.id] = o && o.st !== 'dead' ? x.o : null; } vaultStart(st); }")
rep("  st.itemsV = (st.itemsV || 0) + 1;\n}\n// keep the best item per slot",
    """  // v1.81: some old items are now kept in the vault only, and new ones appear (an old save has to find them)
  if (st.itemsVer < 3) {
    for (const x of ITEMS) {
      if (!(x.id in st.items)) st.items[x.id] = null;
      const h = st.items[x.id];
      if (x.c === 'k' && h && !isVault(h)) { const o = st.officers[h]; st.items[x.id] = o?.fac && o.st === 'active' ? 'K:' + o.fac : null; delete st.itemsF?.[x.id]; }
    }
    st.itemsVer = 3;
  }
  st.itemsV = (st.itemsV || 0) + 1;
}
// keep the best item per slot""")
rep("ks.sort((p, q) => ITEM_BY[q].t - ITEM_BY[p].t", "if (ITEM_BY[ks[0]].c === 'k') continue;\n    ks.sort((p, q) => ITEM_BY[q].t - ITEM_BY[p].t")
span('function itemCache(st) {', '// give item k to officer oid', """function itemCache(st) {
  if (IB.st === st && IB.v === st.itemsV) return IB;
  const m = {}, fx = {}, worn = {}, vt = {};
  const add = (h, S, F) => { const a = m[h] || (m[h] = [0, 0, 0, 0, 0]), f = fx[h] || (fx[h] = {}); S.forEach((v, i) => { a[i] += v; }); for (const k in F) f[k] = (f[k] || 0) + F[k]; };
  for (const [k, h] of Object.entries(st.items || {})) {
    const x = h && ITEM_BY[k]; if (!x) continue;
    if (isVault(h)) {   // a treasure works for the realm that keeps it
      if (x.c !== 'k') continue;
      const v = vt[h.slice(2)] || (vt[h.slice(2)] = { ids: [], e: {}, f: {} });
      v.ids.push(k); for (const y in x.f || {}) v.f[y] = (v.f[y] || 0) + x.f[y];
      for (const y in x.e || {}) { if (typeof x.e[y] === 'object') { v.e[y] = { ...(v.e[y] || {}) }; for (const z in x.e[y]) v.e[y][z] = (v.e[y][z] || 0) + x.e[y][z]; } else v.e[y] = (v.e[y] || 0) + x.e[y]; }
      continue;
    }
    add(h, itemStats(x), itemFxs(x));
    if (x.set) { const w = worn[h] || (worn[h] = {}); w[x.set] = (w[x.set] || 0) + 1; }
  }
  for (const h in worn) for (const b of setsWorn(worn[h])) add(h, b.s, b.f);
  for (const f in vt) vt[f].key = vt[f].ids.sort().join(',');
  IB = { st, v: st.itemsV, m, fx, worn, vt };
  return IB;
}
// the set bonuses an officer gets: w = { set name: pieces }
function setsWorn(w) {
  const L = [];
  for (const n in w || {}) { const b = ITEM_SETS[n].at[w[n]]; if (b) L.push({ n, c: w[n], ...b }); }
  if (Object.keys(ITEM_SETS).every(n => w?.[n])) L.push({ ...ITEM_TRIO, trio: 1 });
  return L;
}
function itemBonus(st, oid) { return itemCache(st).m[oid]; }
const NO_FX = {};
function itemFx(st, oid) { return (st?.items && itemCache(st).fx[oid]) || NO_FX; }
const itemWorn = (st, oid) => (st?.items && itemCache(st).worn[oid]) || NO_FX;
// what the vault treasures of a realm give: e = added to the quốc sách effects, f = added to the skills of all its officers
const vaultFx = (st, fid) => (st?.items && fid && itemCache(st).vt[fid]) || null;
const facFx = (st, fid, key) => vaultFx(st, fid)?.f[key] || 0;
// a realm takes treasures of a beaten one: all of the vault when it is destroyed, one vault treasure when its capital falls
// at the start the treasure of a city (x.at) belongs to its lord, at most three each; the others have to be found
function vaultStart(st) {
  const n = {};
  for (const x of ITEMS.filter(x => x.at).sort((a, b) => b.t - a.t || a.id.localeCompare(b.id))) {
    const f = st.cities[x.at]?.owner;
    if (f && (n[f] || 0) < 3) { n[f] = (n[f] || 0) + 1; st.items[x.id] = 'K:' + f; }
  }
}
function lootVault(st, from, to, all) {
  if (!st.items || !to) return [];
  let ks = vaultOf(st, from);
  if (!all) { ks = ks.filter(k => ITEM_BY[k].c === 'k').sort((a, b) => ITEM_BY[b].t - ITEM_BY[a].t || a.localeCompare(b)); ks = ks.length ? [ks[0]] : []; }
  for (const k of ks) st.items[k] = 'K:' + to;
  if (ks.length) st.itemsV = (st.itemsV || 0) + 1;
  return ks;
}
const lootText = ks => { const L = ks.filter(k => ITEM_BY[k].c === 'k').map(k => ITEM_BY[k].n), r = ks.length - L.length; return ks.length ? ` · đoạt ${[...L, ...(r ? [`${r} món trang bị`] : [])].join(', ')}` : ''; };
// computer realms hand out what lies in their vault: one thing a month, to the officer it suits best
function aiEquip(D, st) {
  if (!st.items) return;
  for (const f of Object.values(st.factions)) {
    if (!f.alive || f.id === st.player) continue;
    const offs = factionOfficers(st, f.id).filter(o => o.st === 'active');
    for (const k of vaultOf(st, f.id).filter(k => ITEM_BY[k].c !== 'k').sort((a, b) => ITEM_BY[b].t - ITEM_BY[a].t || a.localeCompare(b))) {
      const x = ITEM_BY[k], i = itemMain(x), val = o => D.officers[o.id].s[i] + (x.set ? 25 * (itemWorn(st, o.id)[x.set] || 0) : 0);
      const best = offs.filter(o => { const c = itemSlot(st, o.id, x.c); return !c || ITEM_BY[c].t < x.t; }).sort((a, b) => val(b) - val(a) || a.id.localeCompare(b.id))[0];
      if (!best) continue;
      itemPut(st, k, best.id); if (best.id !== f.ruler && best.loy != null) best.loy = Math.min(100, best.loy + ITEM_LOY[x.t]);
      break;
    }
  }
}
""")
rep("  const o = st.officers[oid], x = ITEM_BY[k], old = itemSlot(st, oid, x.c);\n",
    "  const o = st.officers[oid], x = ITEM_BY[k];\n  if (x.c === 'k') { st.items[k] = o.fac ? 'K:' + o.fac : null; if (st.itemsF) delete st.itemsF[k]; st.itemsV = (st.itemsV || 0) + 1; return null; }\n  const old = itemSlot(st, oid, x.c);\n")
rep("if (f.loy && o?.st === 'active' && o.loy != null) o.loy = Math.min(100, o.loy + f.loy);", "if (f.loyM && o?.st === 'active' && o.loy != null) o.loy = Math.min(100, o.loy + f.loyM);")
# skills and gear add up; the vault adds to the best officer of an army
rep("const skFx = (D, oid, key) => oid ? skillsOf(D.balance, D, oid).reduce((a, x) => a + (x.fx?.[key] || 0), 0) : 0;",
    "const skFx = (D, oid, key) => oid ? skillsOf(D.balance, D, oid).reduce((a, x) => a + (x.fx?.[key] || 0), 0) + (itemFx(CUR_ST, oid)[key] || 0) : 0;   // v1.81: worn items too")
rep("const skTop = (D, ids, key) => (ids || []).reduce((a, id) => Math.max(a, skFx(D, id, key)), 0);",
    "const skTop = (D, ids, key) => (ids?.length ? ids.reduce((a, id) => Math.max(a, skFx(D, id, key)), 0) + facFx(CUR_ST, CUR_ST?.officers?.[ids[0]]?.fac, key) : 0);")
rep("(1 + skFx(D, oid, 'grow') / 100)", "(1 + (skFx(D, oid, 'grow') + facFx(st, x.fac, 'grow')) / 100)")
rep("  x.inj = st.turn + a + Math.floor(rand(st) * (b - a + 1));", "  const len = a + Math.floor(rand(st) * (b - a + 1));\n  x.inj = st.turn + (facFx(st, x.fac, 'heal') ? Math.min(1, len) : len);")
rep("(1 + (itemFx(st, oid).duel + skFx(D, oid, 'duel')) / 100)", "(1 + skFx(D, oid, 'duel') / 100)")
rep("(1 - (itemFx(st, d).guard + skFx(D, d, 'duelG')) / 100)", "(1 - skFx(D, d, 'duelG') / 100)")
rep("(1 - (itemFx(st, a).guard + skFx(D, a, 'duelG')) / 100)", "(1 - skFx(D, a, 'duelG') / 100)")
rep("const wm = wound(st, l, 0.4, [1, 3]);", "const wm = wound(st, l, 0.4 + skFx(D, w, 'maim') / 100, [1, 3]);")
rep("(1 - (CUR_ST?.items ? itemFx(CUR_ST, x.id).esc : 0))", "(1 - Math.min(80, skFx(D, x.id, 'esc') + facFx(CUR_ST, x.fac, 'esc')) / 100)")
rep(" * ma * bondMul(D, atk.ids) * valorMul(D, atk.ids);", " * ma * bondMul(D, atk.ids) * valorMul(D, atk.ids) * (1 + skTop(D, atk.ids, 'atkp') / 100);")
rep(" * (atk.defMul || 1) * md * valorMul(D, defIds);", " * (atk.defMul || 1) * md * valorMul(D, defIds) * (1 + skTop(D, defIds, 'hold') / 100);")
rep("(1 - skTop(D, ids, 'sup') / 100)", "(1 - Math.min(90, skTop(D, ids, 'sup')) / 100)", 2)
# quốc sách effects of the vault
rep("S = st?.items ? itemSetsOf(st, fid) : [], H = harem", "V = vaultFx(st, fid), H = harem")
rep("  if (!S.length && !H.key && !G.key) return E;\n  const key = S.join(',') + '|'", "  if (!V && !H.key && !G.key) return E;\n  const key = (V?.key || '') + '|'")
rep("  for (const n of S) for (const [k, v] of Object.entries(ITEM_SETS[n].e)) E2[k] = (E2[k] || 0) + v;\n",
    "  for (const [k, v] of Object.entries(V?.e || {})) { if (typeof v === 'object') { E2[k] = { ...E2[k] }; for (const x in v) E2[k][x] = (E2[k][x] || 0) + v[x]; } else E2[k] = (E2[k] || 0) + v; }\n")
# taking a capital or the last city
rep("  let exodus = '';\n", "  let exodus = '', loot = [];\n")
rep("    if (lf.capital === city.key && others.length) {\n", "    if (fac && (lf.capital === city.key || !others.length)) loot = lootVault(st, loser, fac, !others.length);\n    if (lf.capital === city.key && others.length) {\n")
rep("  return exodus + (saved.length", "  return exodus + lootText(loot) + (saved.length")
rep("  itemsCheck(st, true);\n", "  itemsCheck(st, true);\n  aiEquip(D, st);\n")
rep("tìm được ${x.set ? 'thần khí' : 'bảo vật'} ${x.n}${x.set ? ` (${x.set})` : ''}", "tìm được ${x.set ? 'thần khí' : 'bảo vật'} ${x.n}${x.set ? ` (${x.set})` : ''}${x.c === 'k' ? `, cất vào bảo khố: ${x.d}` : ''}")

# vault treasures are rarer than gear: about one find in 250 searches, else the computer realms gather them all in a year
rep("(r < 0.01 ? ITEM_BY[k].set : r < 0.05 && !ITEM_BY[k].set)", "(r < 0.01 ? ITEM_BY[k].set : r < 0.014 ? ITEM_BY[k].c === 'k' : r < 0.05 && !ITEM_BY[k].set && ITEM_BY[k].c !== 'k')")

# ---- interface
rep("const ITEM_CAT = { w: 'Binh khí', a: 'Giáp trụ', m: 'Ngự cụ', t: 'Bảo vật' };", "const ITEM_CAT = { w: 'Binh khí', a: 'Giáp trụ', m: 'Ngự cụ', t: 'Bảo vật', k: 'Trấn khố' };\nconst itemLine = x => (x.c === 'k' ? x.d : stWords(itemStats(x)));")
span('function itemFxText(x) {', 'function itemHolder(', "function itemFxText(x) { return x.c === 'k' ? [] : fxWords(itemFxs(x)); }\n")
rep("(isVault(hd) || !knownItems(hd))) { hid", "ITEM_BY[k].c !== 'k' && (isVault(hd) || !knownItems(hd))) { hid")
span("    const mineSets = itemSetsOf(st, st.player);", "    return h + `</div>`;\n  }\n  if (g.f === 'vault')", """    const W = offs.map(o => ({ id: o.id, w: itemWorn(st, o.id) }));
    h += `<p class="nt-hint">Một tướng mặc càng nhiều món cùng bộ càng mạnh. ${esc(ITEM_TRIO.n)}: một tướng mặc đủ cả ba bộ, mỗi bộ ít nhất một món, mọi chỉ số +3.</p>`;
    for (const [n, S] of Object.entries(ITEM_SETS)) {
      const ks = ITEMS.filter(x => x.set === n).map(x => x.id);
      const have = ks.filter(k => { const hd = st.items[k]; return hd && (hd === 'K:' + st.player || st.officers[hd]?.fac === st.player); });
      const top = W.filter(o => o.w[n]).sort((a, b) => b.w[n] - a.w[n])[0], c = top?.w[n] || 0;
      h += `<div class="eq-row w set${c > 1 ? ' on' : ''}"><div class="t"><b>${esc(n)} · ${esc(S.n)}</b><small>Hợp với ${esc(S.w)} · ta có ${have.length}/${ks.length} món${c ? ` · <em>${esc(D.officers[top.id].n)} mặc ${c}</em>` : ''}</small>
        ${Object.entries(S.at).map(([q, b]) => `<small class="setl${c == q ? ' on' : ''}"><b>${q} món</b> ${esc(setWords(b))}</small>`).join('')}
        <div class="its">${ks.map(k => st.items[k] ? itemThumb(k) : `<span class="itc t3 unk"><img src="${ITEM_IMG[k]}" alt=""><i>?</i></span>`).join('')}</div></div></div>`;
    }
""")
rep("    if (!vault.length) h += `<p class=\"nt-hint\">Bảo khố trống.", """    const kho = vault.filter(k => ITEM_BY[k].c === 'k').sort((a, b) => ITEM_BY[b].t - ITEM_BY[a].t || a.localeCompare(b));
    h += `<div class="eq-row w"><div class="t"><b>Trấn khố chi bảo</b><small>Không mặc được, chỉ cần nằm trong bảo khố là có lợi cho cả thế lực. Có thêm khi Tìm kiếm, Đòi bảo vật, chiếm thủ phủ hoặc diệt thế lực khác.</small></div></div>`;
    h += kho.length ? `<div class="eq-pick">${kho.map(k => { const x = ITEM_BY[k]; return `<button class="orow" data-a="it-open" data-v="${k}"><span class="itc t${x.t}"><img src="${ITEM_IMG[k]}" alt=""></span><b>${esc(x.n)}<small>${esc(x.d)}</small></b></button>`; }).join('')}</div>` : '<p class="nt-hint">Ta chưa có món trấn khố nào.</p>';
    if (vault.length === kho.length) h += `<p class="nt-hint">Chưa có trang bị nào để ban cho tướng.""")
rep("  const fx = itemFxText(x), S = x.set && ITEM_SETS[x.set];\n", "  const fx = itemFxText(x), S = x.set && ITEM_SETS[x.set], kd = ITEM_KIND[x.kd];\n")
rep("<span>${ITEM_CAT[x.c]} · ${ITEM_TIER[x.t]}${x.set", "<span>${ITEM_CAT[x.c]}${kd ? ' · ' + kd.n : ''} · ${ITEM_TIER[x.t]}${x.set")
rep("<p class=\"it-b\">+${ITEM_PLUS[x.t]} ${ITEM_STATN[x.k]}</p>", "<p class=\"it-b\">${esc(itemLine(x))}</p>${x.c === 'k' ? '<p class=\"it-fx\">Có tác dụng cho cả thế lực khi nằm trong bảo khố, không mặc được</p>' : ''}")
rep("    ${S ? `<p class=\"it-fx set\">Bộ ${esc(S.n)} (đủ 4 món): ${esc(S.d)}</p>` : ''}<p>Đang ở", "    <p>Đang ở")
rep("${x.src ? ' · ' + esc(x.src) : ''}</p></div></div>`;", "${x.src ? ' · ' + esc(x.src) : ''}</p></div></div>${S ? `<div class=\"it-set\"><b>${esc(x.set)} · ${esc(S.n)}</b>${Object.entries(S.at).map(([q, b]) => `<p>Mặc ${q} món: ${esc(setWords(b))}</p>`).join('')}</div>` : ''}`;")
rep("  if (mineOff || myVault) {\n", "  if (x.c !== 'k' && (mineOff || myVault)) {\n")
rep("  if (!tt || tt.fac !== st.player || tt.st !== 'active' || from === to) return;\n", "  if (x.c === 'k' || !tt || tt.fac !== st.player || tt.st !== 'active' || from === to) return;\n")
rep("<small>+${ITEM_PLUS[x.t]} ${ITEM_STATN[x.k]} · ${ITEM_TIER[x.t]}</small></b></button>`; }).join('')}</div>`", "<small>${esc(itemLine(x))} · ${ITEM_TIER[x.t]}</small><small>${esc(itemFxText(x).join(' · '))}</small></b></button>`; }).join('')}</div>`")
rep("<small>+${ITEM_PLUS[x.t]} ${ITEM_STATN[x.k]} · ${ITEM_TIER[x.t]}</small><small>${isVault(h)", "<small>${esc(itemLine(x))} · ${ITEM_TIER[x.t]}</small><small>${isVault(h)")
rep("${esc(x.s || '')} · +${ITEM_PLUS[x.t]} ${ITEM_STATN[x.k] || ''}</small>", "${esc(ITEM_KIND[x.kd]?.n || '')} · ${esc(itemLine(x))}</small>")
rep("(ITEM_BY[k].set || (!isVault(st.items[k])", "(ITEM_BY[k].set || ITEM_BY[k].c === 'k' || (!isVault(st.items[k])")
span("  if (fx.duel) notes.push(`Đấu tướng +${fx.duel}% sức`);", "  // v1.25 (Nam): wounds", "  for (const b of setsWorn(itemWorn(st, oid))) notes.push(b.trio ? b.n : `${b.n} ${b.c}/4`);\n  notes.push(...fxWords(fx));\n")
i = s.index('.it-fx { font-size: 14px;')
s = s[:i] + ".eq-row .t > .setl { margin-top: 2px; opacity: .8; } .eq-row .t > .setl b { color: #8c1e10; } .eq-row .t > .setl.on { opacity: 1; color: #2f7d1e; font-weight: 700; }\n" + s[i:]
s = s.replace('.it-fx { font-size: 14px;', '''.it-set { margin: 0 0 8px; padding: 6px 10px; border: 1px solid #c9a24f; border-radius: 8px; background: #fbf0d2; font-size: 13px; color: #5a3a1e; } .it-set b { color: #8c1e10; } .it-set p { margin: 2px 0; }
#sheetbody .eq-pick { max-height: none; }
#sheetbody .eq-pick .orow:not(.dpr), .eq-pick .orow[data-a="it-give"] { width: 100%; border: 1.5px solid #c9a24f; border-radius: 8px; background: linear-gradient(#fcf4de, #f1e0ba); margin-bottom: 5px; text-align: left; height: auto; }
.eq-pick .orow small { white-space: normal; overflow: visible; }
.it-fx { font-size: 14px;''', 1)
for w in ('ITEM_PLUS', 'ITEM_ESC', 'ITEM_FXN', 'itemSetsOf'):
    if w in s: sys.exit(f'left over: {w} near {s[s.index(w) - 80:s.index(w) + 80]!r}')
s, k = re.subn(r"const GAME_VER = '[^']*';", f"const GAME_VER = '{ver}';", s, count=1)
assert k == 1
open(dst, 'w', encoding='utf-8').write(s)
if '-v' in sys.argv:
    for x in items: print(x['id'], x['n'], '|', x.get('kd') or x['d'])
