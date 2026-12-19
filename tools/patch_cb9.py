"""v1.25+ (Nam 2026-12-19 20:51): kinship, coming of age, growth from deeds, wounds.
- Kin: father/mother/child, brothers (same parent, or listed below), clan cousins, sworn brothers. Officers of one army who
  are kin fight harder: +8% attack power per related pair, at most +20% (attacker only).
- Kin of the ruler: loyalty aims 10 higher than before (kinBonus 25 -> 35), drifts down at half speed, and unpaid pay,
  hunger, capture and the urge to leave hit them half as hard.
- Coming of age (Nam 21:21: direct line only, brothers may serve rivals): a not-yet-debuted officer whose parent or
  grandparent serves a faction joins it by himself in January of the year he turns 15, in that relative's city.
- Growth (each stat at most +10 / -10 from deeds): every 3 battles won -> Thống +1; every 2 duels won -> Võ +1; every
  2 duels lost -> Võ -1; finding talent or intel / bribing (8 points) -> Trí +1; every 10 development tasks -> Chính +1;
  every 4 successful persuasions or embassies -> Uy +1.
- Wounds: officers of a beaten army (not captured) are wounded 20% of the time for 2-4 months; a lost duel wounds 40% of
  the time for 1-3 months. A wounded officer cannot march to attack or duel until healed.
Usage: python3 -I patch_cb9.py <in> <out> <version>
"""
import sys, json
src, dst, ver = sys.argv[1:4]
s = open(src, encoding='utf-8').read()
def sub(a, b, n=1):
    global s
    assert s.count(a) == n, (s.count(a), a[:80]); s = s.replace(a, b)

# ---------- a refund mark from an earlier month must not block growth
sub("""  const B = D.balance, o = st.officers[oid], t = o.task;
  if (!t) return null;
  if (t.done)""", """  const B = D.balance, o = st.officers[oid], t = o.task;
  if (!t) return null;
  delete o._ref;
  if (t.done)""")

# ---------- stat includes growth
sub("const stat = (D, oid, name) => D.officers[oid].s[STAT[name]] + ((CUR_ST && CUR_ST.items && itemBonus(CUR_ST, oid)?.[STAT[name]]) || 0);",
    "const stat = (D, oid, name) => D.officers[oid].s[STAT[name]] + ((CUR_ST && CUR_ST.items && itemBonus(CUR_ST, oid)?.[STAT[name]]) || 0) + (CUR_ST?.officers?.[oid]?.g?.[STAT[name]] || 0);\n"
    + r"""// v1.25 (Nam): kin (blood: parents, children, brothers, clan cousins) and sworn brothers, built once per data set
function kinMap(D) {
  if (D._kin) return D._kin;
  const M = new Map(), add = (a, b, t) => { if (a === b || !D.officers[a] || !D.officers[b]) return; if (!M.has(a)) M.set(a, new Map()); const m = M.get(a); if (!m.has(b) || t === 'blood') m.set(b, t); };
  const par = new Map();
  for (const o of Object.values(D.officers)) for (const [t, id] of o.r || []) {
    const k = t === 'sworn_brother' ? 'sworn' : t === 'spouse' ? 'spouse' : 'blood';
    add(o.id, id, k); add(id, o.id, k);
    if (t === 'father' || t === 'mother') { if (!par.has(id)) par.set(id, new Set()); par.get(id).add(o.id); }
    if (t === 'child') { if (!par.has(o.id)) par.set(o.id, new Set()); par.get(o.id).add(id); }
  }
  for (const kids of par.values()) for (const a of kids) for (const b of kids) add(a, b, 'blood');
  return (D._kin = M);
}
const kinOf = (D, a, b) => kinMap(D).get(a)?.get(b) || null;
// parents and grandparents (direct line only)
function parentsOf(D, id) { const me = D.officers[id], out = new Set((me?.r || []).filter(([t]) => t === 'father' || t === 'mother').map(([, x]) => x)); for (const o of Object.values(D.officers)) if ((o.r || []).some(([t, x]) => t === 'child' && x === id)) out.add(o.id); return [...out].filter(x => D.officers[x]); }
const ancestorsOf = (D, id) => { const p = parentsOf(D, id); return [...new Set([...p, ...p.flatMap(x => parentsOf(D, x))])]; };
const isKinR = (D, a, b) => !!kinOf(D, a, b);   // any tie, the spouse too (for the ruler's people)
// v1.25 (Nam): kin or sworn brothers in one army fight harder
const BOND = { per: 0.08, max: 0.2 };
function bondPairs(D, ids) { let n = 0; for (let i = 0; i < ids.length; i++) for (let j = i + 1; j < ids.length; j++) { const t = kinOf(D, ids[i], ids[j]); if (t === 'blood' || t === 'sworn') n++; } return n; }
const bondMul = (D, ids) => 1 + Math.min(BOND.max, BOND.per * bondPairs(D, ids || []));
// v1.25 (Nam): officers grow from what they do; wounds take months to heal
const GROW = { b: [0, 3], dw: [1, 2], dl: [1, 2, -1], i: [2, 8], gv: [3, 10], c: [4, 4], cap: 10 };
const STATN_VI = ['Thống', 'Võ', 'Trí', 'Chính', 'Uy'];
function growAdd(D, st, oid, k, n = 1) {
  const x = st.officers[oid]; if (!x || x.st !== 'active') return '';
  const [si, th, dv = 1] = GROW[k];
  x.xp = x.xp || {}; x.xp[k] = (x.xp[k] || 0) + n;
  if (x.xp[k] < th) return '';
  x.xp[k] -= th; x.g = x.g || [0, 0, 0, 0, 0];
  const base = D.officers[oid].s[si], nv = Math.max(-GROW.cap, Math.min(GROW.cap, x.g[si] + dv));
  if (nv === x.g[si] || (dv > 0 && base + nv > 100) || base + nv < 1) return '';
  x.g[si] = nv;
  return `${D.officers[oid].n} ${STATN_VI[si]} ${dv > 0 ? '+1' : '−1'}`;
}
const injLeft = (st, oid) => st ? Math.max(0, (st.officers?.[oid]?.inj || 0) - st.turn) : 0;
function wound(st, oid, p, [a, b]) {
  const x = st.officers[oid];
  if (!x || x.st !== 'active' || rand(st) >= p) return '';
  x.inj = st.turn + a + Math.floor(rand(st) * (b - a + 1));
  return `${D_N(oid)} bị thương`;
}
let D_N = id => id;
// after a battle: the winners count a victory, the beaten (still free) may be wounded
function afterBattle(D, st, winIds, loseIds, show) {
  D_N = id => D.officers[id].n;
  const out = [];
  for (const id of winIds) { const x = st.officers[id]; if (!x || x.st !== 'active') continue; x.rec = x.rec || {}; x.rec.bw = (x.rec.bw || 0) + 1; const m = growAdd(D, st, id, 'b'); if (m) out.push(m); }
  for (const id of loseIds) { const x = st.officers[id]; if (!x || x.st !== 'active') continue; x.rec = x.rec || {}; x.rec.bl = (x.rec.bl || 0) + 1; const m = wound(st, id, 0.2, [2, 4]); if (m) out.push(m); }
  return show && out.length ? ' · ' + out.join(', ') : '';
}""")

# ---------- UI stat cells: item + growth in brackets
sub("const sv = (oid, i) => { const b = (A.st?.items && itemBonus(A.st, oid)?.[i]) || 0, v = A.D.officers[oid].s[i] + b; return b ? `${v}<small class=\"ib\">(+${b})</small>` : `${v}`; };",
    "const sv = (oid, i) => { const b = ((A.st?.items && itemBonus(A.st, oid)?.[i]) || 0) + (A.st?.officers?.[oid]?.g?.[i] || 0), v = A.D.officers[oid].s[i] + b; return b ? `${v}<small class=\"ib\">(${b > 0 ? '+' : ''}${b})</small>` : `${v}`; };")

# ---------- duel: wounded officers cannot duel; growth and wounds from duels
sub("const duelOk = (D, oid) => D.officers[oid].s[STAT.STR] >= DUEL.minStr;",
    "const duelOk = (D, oid) => D.officers[oid].s[STAT.STR] >= DUEL.minStr && !injLeft(CUR_ST, oid);")
sub("""    res.pa = Math.round(pa); res.pd = Math.round(pd); res.res = pa >= pd ? 'won' : 'lost';
  }""",
"""    res.pa = Math.round(pa); res.pd = Math.round(pd); res.res = pa >= pd ? 'won' : 'lost';
    // v1.25 (Nam): duels won raise Võ, duels lost lower it and may wound
    D_N = id => D.officers[id].n;
    const w = res.res === 'won' ? a : d, l = res.res === 'won' ? d : a, notes = [];
    for (const [id, k] of [[w, 'dw'], [l, 'dl']]) { const x = st.officers[id]; x.rec = x.rec || {}; x.rec[k] = (x.rec[k] || 0) + 1; const m = growAdd(D, st, id, k); if (m) notes.push(m); }
    const wm = wound(st, l, 0.4, [1, 3]); if (wm) notes.push(wm);
    if (notes.length) res.notes = notes;
  }""")

# ---------- battle: kin bond on the attacking army
sub("  const qa = strength(B, D, 1, atk.training, atk.ids, false) * (atk.power || 1) * techAtkMul(D, CUR_ST, atk) * ma;",
    "  const qa = strength(B, D, 1, atk.training, atk.ids, false) * (atk.power || 1) * techAtkMul(D, CUR_ST, atk) * ma * bondMul(D, atk.ids);")

# ---------- loyalty: the ruler's kin
sub("      const kin = D.officers[o.id].r.some(([, id]) => id === f.ruler) || D.officers[f.ruler]?.r.some(([, id]) => id === o.id);",
    "      const kin = isKinR(D, o.id, f.ruler);")
sub("      if (o.loy > target) o.loy = Math.max(target, o.loy - L.driftStep);",
    "      if (o.loy > target) o.loy = Math.max(target, o.loy - L.driftStep * (kin ? 0.5 : 1));")
sub("for (const o of factionOfficers(st, f.id)) if (o.id !== f.ruler) o.loy = Math.max(0, o.loy - B.loyalty.unpaidPenalty);",
    "for (const o of factionOfficers(st, f.id)) if (o.id !== f.ruler) o.loy = Math.max(0, o.loy - B.loyalty.unpaidPenalty * (isKinR(D, o.id, f.ruler) ? 0.5 : 1));")
sub("for (const o of factionOfficers(st, f.id)) if (o.id !== f.ruler) o.loy = Math.max(0, o.loy - B.loyalty.starvePenalty);",
    "for (const o of factionOfficers(st, f.id)) if (o.id !== f.ruler) o.loy = Math.max(0, o.loy - B.loyalty.starvePenalty * (isKinR(D, o.id, f.ruler) ? 0.5 : 1));")
sub("      if (rand(st) < (B.loyalty.leaveBelow - o.loy) / B.loyalty.leaveChanceDiv) {",
    "      if (rand(st) < (B.loyalty.leaveBelow - o.loy) / B.loyalty.leaveChanceDiv * (isKinR(D, o.id, f.ruler) ? 0.5 : 1)) {")
sub("      if (x.loy != null) x.loy = Math.max(0, x.loy - B.loyalty.capturedLoss);",
    "      if (x.loy != null) x.loy = Math.max(0, x.loy - B.loyalty.capturedLoss * (x.fac && st.factions[x.fac] && isKinR(D, x.id, st.factions[x.fac].ruler) ? 0.5 : 1));")

# ---------- coming of age: kin join by themselves at 15
sub("""    if (o.st === 'future' && st.month === 1 && d.de != null && d.de <= st.year) {""",
"""    // v1.25 (Nam): a child or grandchild of someone serving a faction joins it by himself at 15 (brothers may serve rivals)
    if (o.st === 'future' && st.month === 1 && d.b != null && st.year >= d.b + 15) {
      const rels = ancestorsOf(D, o.id).map(id => st.officers[id]).filter(x => x?.st === 'active' && st.factions[x.fac]?.alive)
        .sort((p, q) => (st.factions[q.fac].ruler === q.id) - (st.factions[p.fac].ruler === p.id));
      const rl = rels[0];
      if (rl) {
        const f = st.factions[rl.fac], own = st.cities[rl.city]?.owner === f.id ? rl.city : (factionCities(st, f.id).find(c => c.key === f.capital) || factionCities(st, f.id)[0])?.key;
        if (own) {
          o.st = 'active'; o.fac = f.id; o.city = own; o.known = []; o.cd = {}; delete o.stay;
          o.loy = Math.min(100, D.balance.loyalty.persuadedStart + JOIN.loyBonus + (isKinR(D, o.id, f.ruler) ? 10 : 0));
          say(f.id, `${d.n} tròn 15 tuổi, theo ${D.officers[rl.id].n} gia nhập ở ${D.cities[own].name.vi}`);
          continue;
        }
      }
    }
    if (o.st === 'future' && st.month === 1 && d.de != null && d.de <= st.year) {""")

# ---------- attack task: wounded officers stay home
sub("""      if (atPeace(st, o.fac, tc.owner)) return fail('Đang đình chiến hoặc đồng minh');
      // officers who attack the same city""",
"""      if (atPeace(st, o.fac, tc.owner)) return fail('Đang đình chiến hoặc đồng minh');
      if (injLeft(st, oid)) return fail(`Đang bị thương, còn ${injLeft(st, oid)} tháng`);
      // officers who attack the same city""")

# ---------- battle results: growth and wounds
sub("""        tc.gov = null; ensureGovernor(D, st, tc); for (const k of homes.keys()) ensureGovernor(D, st, st.cities[k]);""",
"""        tc.gov = null; ensureGovernor(D, st, tc); for (const k of homes.keys()) ensureGovernor(D, st, st.cities[k]);
        const gNote = afterBattle(D, st, ids, DA.defIds, o.fac === st.player);""")
sub("""(joinT > 0 ? ` · ${joinT.toLocaleString('vi')} hàng binh nhập ngũ` : '');""",
    """(joinT > 0 ? ` · ${joinT.toLocaleString('vi')} hàng binh nhập ngũ` : '') + gNote;""")
sub("""        const cn = caught.length ? ` · ${caught.map(id => name(D, id)).join(', ')} bị bắt` : '';""",
"""        const cn = (caught.length ? ` · ${caught.map(id => name(D, id)).join(', ')} bị bắt` : '') + afterBattle(D, st, DA.defIds, ids.filter(id => !caught.includes(id)), o.fac === st.player);""")

# ---------- deeds: development (Chính), persuasion and embassies (Uy), search and bribes (Trí)
sub("""  o.task = null;
  return other && msg ? { text: msg, other } : msg;
}""",
"""  // v1.25 (Nam): growth from deeds
  if (o.st === 'active' && msg && !o._ref) {
    let gm = '';
    if (DEV_TASKS.has(t.type) || t.type === 'stab') gm = growAdd(D, st, oid, 'gv');
    else if (t.type === 'persuade' && /được/.test(msg)) gm = growAdd(D, st, oid, 'c');
    else if (t.type === 'diplo' && other) gm = growAdd(D, st, oid, 'c');
    else if (t.type === 'bribe' && other) gm = growAdd(D, st, oid, 'i', 2);
    else if (t.type === 'search' && /nhân tài|dò ra/.test(msg)) gm = growAdd(D, st, oid, 'i', /nhân tài/.test(msg) ? 2 : 1);
    if (gm && o.fac === st.player) msg += ` · ${gm}`;
  }
  o.task = null;
  return other && msg ? { text: msg, other } : msg;
}""")

# ---------- officer card: wounds, kin, record
sub("""  if (fx.esc) notes.push(`${Math.round(fx.esc * 100)}% thoát khi bại trận`); if (fx.loy) notes.push(`Trung thành +${fx.loy}/tháng`);""",
"""  if (fx.esc) notes.push(`${Math.round(fx.esc * 100)}% thoát khi bại trận`); if (fx.loy) notes.push(`Trung thành +${fx.loy}/tháng`);
  // v1.25 (Nam): wounds, kin serving the same lord, deeds
  const extra = [];
  if (injLeft(st, oid)) extra.push(`Bị thương: còn ${injLeft(st, oid)} tháng, chưa xuất chinh hay đấu tướng được`);
  const kinHere = o?.fac ? [...(kinMap(D).get(oid) || new Map())].filter(([id, t]) => t !== 'spouse' && st.officers[id]?.st === 'active' && st.officers[id].fac === o.fac).map(([id, t]) => D.officers[id].n + (t === 'sworn' ? ' (kết nghĩa)' : '')) : [];
  if (kinHere.length) extra.push(`Thân tộc cùng phe: ${kinHere.join(', ')}`);
  const rc = o?.rec; if (rc && (rc.bw || rc.bl || rc.dw || rc.dl)) extra.push(`Chiến tích: thắng ${rc.bw || 0}, thua ${rc.bl || 0} trận; đấu tướng thắng ${rc.dw || 0}, thua ${rc.dl || 0}`);""")
sub("""${notes.length ? `<p class="oc-fx">✦ ${esc(notes.join(' · '))}</p>` : ''}` : '<p class="oc-fx unk">Trang bị: chưa rõ, phải giao chiến mới biết.</p>'}</div></div>""",
    """${notes.length ? `<p class="oc-fx">✦ ${esc(notes.join(' · '))}</p>` : ''}` : '<p class="oc-fx unk">Trang bị: chưa rõ, phải giao chiến mới biết.</p>'}${extra.map(t => `<p class="oc-fx">✦ ${esc(t)}</p>`).join('')}</div></div>""")

# ---------- attack window: wounded officers marked; bond shown in the forecast
sub("""${esc(d.n)}${lead ? ' <small class="lead">chủ tướng</small>' : ''}</b>""",
    """${esc(d.n)}${lead ? ' <small class="lead">chủ tướng</small>' : ''}${injLeft(st, o.id) ? ' <small class="warn">bị thương</small>' : ''}</b>""")
sub("""${row('🌾', 'Lương hành quân', `×${B.economy.attackFoodMult} trong tháng`)}</div></details>`;""",
    """${row('🌾', 'Lương hành quân', `×${B.economy.attackFoodMult} trong tháng`)}${bondPairs(D, AR.ids) ? row('🤝', 'Thân tộc đồng lòng', `+${Math.round((bondMul(D, AR.ids) - 1) * 100)}% sức đánh`) : ''}</div></details>`;""")

# ---------- data: brothers and clan cousins missing from the officer list; ruler's kin bonus
i = s.index('window.__TQ_DATA__=') + len('window.__TQ_DATA__=')
d, n = json.JSONDecoder().raw_decode(s[i:])
O = d['officers']['officers']; byn = {}
for o in O: byn.setdefault(o['n'], []).append(o)
SIB = [['Viên Thiệu', 'Viên Thuật'], ['Tào Nhân', 'Tào Thuần'], ['Gia Cát Cẩn', 'Gia Cát Lượng'], ['Tôn Kiên', 'Tôn Tĩnh'],
       ['Tư Mã Lãng', 'Tư Mã Ý', 'Tư Mã Phu'], ['Lưu Kỳ', 'Lưu Tông'], ['Trương Lỗ', 'Trương Vệ'], ['Trương Giác', 'Trương Bảo', 'Trương Lương'],
       ['Mã Lương', 'Mã Tắc'], ['Tuân Úc', 'Tuân Thầm'], ['Đại Kiều', 'Tiểu Kiều'], ['Khoái Lương', 'Khoái Việt']]
COUS = [['Tào Tháo', 'Tào Nhân'], ['Tào Tháo', 'Tào Hồng'], ['Tào Tháo', 'Tào Thuần'], ['Tào Tháo', 'Hạ Hầu Đôn'], ['Tào Tháo', 'Hạ Hầu Uyên'],
        ['Hạ Hầu Đôn', 'Hạ Hầu Uyên'], ['Tào Tháo', 'Tào Hưu'], ['Tôn Sách', 'Tôn Hoàn'], ['Tôn Quyền', 'Tôn Du'], ['Tuân Úc', 'Tuân Du']]
added = 0
for t, gs in (('sibling', SIB), ('kin', COUS)):
    for g in gs:
        os_ = [byn[nm][0] for nm in g if len(byn.get(nm, [])) == 1]
        assert len(os_) == len(g), g
        for a in os_:
            for b in os_:
                if a is not b and not any(x == b['id'] for _, x in a['r']): a['r'].append([t, b['id']]); added += 1
print('relations added', added)
L = d['balance']['loyalty']; assert L['kinBonus'] == 25; L['kinBonus'] = 35
L['_v125'] = 'v1.25 (Nam): họ hàng/kết nghĩa của chúa công: trung thành hướng tới mức cao hơn (+35), giảm chậm một nửa, bị trừ (thiếu bổng, thiếu lương, bị bắt, bỏ đi) một nửa'
d['balance']['version'] = 'v' + ver
s = s[:i] + json.dumps(d, ensure_ascii=False, separators=(',', ':')) + s[i + n:]
import re
m = re.search(r"GAME_VER = '([0-9.]+)'", s); s = s.replace(m.group(0), f"GAME_VER = '{ver}'")
open(dst, 'w', encoding='utf-8').write(s)
