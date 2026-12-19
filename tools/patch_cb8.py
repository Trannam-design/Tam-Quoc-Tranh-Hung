"""v1.24 (Nam 2026-12-19 07:35/07:37): hợp binh for the player's own attack, and defence a little weaker.
- Hợp binh: in the attack window, our other cities that have a road to the target can join the same battle; each sends
  its best idle commander (by CMD) and the troops chosen on its slider. All armies fight as one (resolveTask already
  merges every attack order of a faction on the same target). The forecast counts the whole joint army.
- Defence a little weaker: combat.defBreak .55 -> .50 (city breaks sooner), wallDiv 1500 -> 2000 (walls count less).
Usage: python3 -I patch_cb8.py <in> <out>
"""
import sys, json, re
src, dst = sys.argv[1:3]
s = open(src, encoding='utf-8').read()
def sub(a, b):
    global s
    assert s.count(a) == 1, a[:70]; s = s.replace(a, b)

# ---- engine: attackNow takes the joining armies
sub("function attackNow(D, st, ids, target, troops) {",
    "function attackNow(D, st, ids, target, troops, joins) {")
sub("""    done.push(id);
  }
  const fac = st.officers[ids[0]].fac, loser = st.cities[target].owner;""",
"""    done.push(id);
  }
  // v1.24 (Nam): hợp binh, our other cities with a road to the target send one commander each with their troops
  const froms = new Map(ids.map(id => [id, from]));
  for (const j of joins || []) {
    const x = st.officers[j.id];
    if (!x || x.task || x.fac !== st.officers[ids[0]].fac || x.city === from) continue;
    const r = assignTask(D, st, j.id, { type: 'attack', target, troops: j.troops });
    if (!r.ok) return undo({ ok: false, reason: `${D.officers[j.id].n}: ${r.reason}` });
    done.push(j.id); froms.set(j.id, x.city);
  }
  const fac = st.officers[ids[0]].fac, loser = st.cities[target].owner;""")
sub("  for (const id of ids) if (st.officers[id].st === 'active') st.officers[id].task = { type: 'fought', target, from, done: true };",
    "  for (const id of done) if (st.officers[id].st === 'active') st.officers[id].task = { type: 'fought', target, from: froms.get(id), done: true };")

# ---- UI: joining cities in the attack window
sub("""  g.troops = Math.min(g.troops, here.troops);
  let h = `<div class="ribbon"><b>⚔️ Xuất chinh</b>""",
"""  g.troops = Math.min(g.troops, here.troops);
  if (g.joinT !== g.target) { g.join = {}; g.joinT = g.target; }
  const jc = atkJoinable(g);
  for (const k of Object.keys(g.join)) if (!jc.some(j => j.k === k)) delete g.join[k];
  let h = `<div class="ribbon"><b>⚔️ Xuất chinh</b>""")
sub("""<p class="stay" id="astay"></p>`;""",
"""<p class="stay" id="astay"></p>`;
  if (g.target && jc.length) {
    h += `<div class="sec">4. Hợp binh <small>(thành ta có đường đến ${esc(D.cities[g.target].name.vi)})</small></div><div class="hbl">`;
    for (const j of jc) {
      const on = g.join[j.k] != null, c = st.cities[j.k], ok = j.id && c.troops >= min;
      h += `<div class="hbrow${on ? ' on' : ''}"><button class="chip${on ? ' on' : ''}" data-a="atk-join" data-v="${j.k}" ${ok ? '' : 'disabled'}><b>${on ? '✓ ' : ''}${esc(D.cities[j.k].name.vi)}</b><small>${j.id ? esc(D.officers[j.id].n) + ' · Thống ' + stat(D, j.id, 'CMD') : 'không có tướng rảnh'} · ⚔ ${short(c.troops)}</small></button>`;
      if (on) h += `<label class="troops hbt"><input type="range" class="hbr" data-k="${j.k}" min="${min}" max="${c.troops}" step="100" value="${g.join[j.k]}"> <b class="hbv">${fmt(g.join[j.k])}</b>/${fmt(c.troops)}</label>`;
      h += `</div>`;
    }
    h += `</div>`;
  }""")
sub("""  if (trp) { trp.addEventListener('input', upd); upd(); }
}""",
"""  if (trp) { trp.addEventListener('input', upd); upd(); }
  for (const r of document.querySelectorAll('.hbr')) r.addEventListener('input', () => { g.join[r.dataset.k] = +r.value; r.parentNode.querySelector('.hbv').textContent = fmt(+r.value); upd(); });
}
// v1.24 (Nam): our cities (other than the one attacking) that have a road to the target, with their best idle commander
function atkJoinable(g) {
  const { D, st } = A;
  if (!g.target) return [];
  return D.adj[g.target].filter(k => k !== g.from && st.cities[k].owner === st.player).map(k => {
    const o = officersIn(st, k, st.player).filter(x => !x.task).sort((a, b) => stat(D, b.id, 'CMD') - stat(D, a.id, 'CMD'))[0];
    return { k, id: o ? o.id : null };
  });
}
// the whole army: the main city plus the joining cities
function atkArmy(g) {
  const { st } = A, here = st.cities[g.from];
  const joins = atkJoinable(g).filter(j => j.id && g.join && g.join[j.k] != null).map(j => ({ k: j.k, id: j.id, troops: Math.min(g.join[j.k], st.cities[j.k].troops) }));
  const troops = g.troops + joins.reduce((a, j) => a + j.troops, 0);
  const training = troops ? Math.round((g.troops * here.training + joins.reduce((a, j) => a + j.troops * st.cities[j.k].training, 0)) / troops) : here.training;
  return { troops, training, joins, ids: [...g.ids, ...joins.map(j => j.id)] };
}""")
sub("""  const F = battleForecast(B, D, { troops: g.troops, training: here.training, ids: DA.ids, power: cityBld(B, here, 'power'), mA: DA.mA, mD: DA.mD }, c, defIds);""",
"""  const AR = atkArmy(g);
  const F = battleForecast(B, D, { troops: AR.troops, training: AR.training, ids: [...DA.ids, ...AR.joins.map(j => j.id)], power: cityBld(B, here, 'power'), mA: DA.mA, mD: DA.mD }, c, defIds);""")
sub("""  const la = leaderOf(D, g.ids), ld = defIds.length ? leaderOf(D, defIds) : null;""",
    """  const la = leaderOf(D, AR.ids), ld = defIds.length ? leaderOf(D, defIds) : null;""")
sub("""[['Quân số', fmt(g.troops)], ['Sĩ khí', g.mA], ['Huấn luyện', here.training], ['Chỉ huy', la ? stat(D, la, 'CMD') : B.combat.noLeaderCmd], ['Võ lực TB', avg(g.ids, 'STR')], ['Trí lực TB', avg(g.ids, 'INT')]]""",
    """[['Quân số', fmt(AR.troops)], ['Sĩ khí', g.mA], ['Huấn luyện', AR.training], ['Chỉ huy', la ? stat(D, la, 'CMD') : B.combat.noLeaderCmd], ['Võ lực TB', avg(AR.ids, 'STR')], ['Trí lực TB', avg(AR.ids, 'INT')]]""")
sub("""  const r = attackNow(D, st, g.ids, g.target, g.troops);""",
    """  const r = attackNow(D, st, g.ids, g.target, g.troops, atkArmy(g).joins);""")
sub("""    case 'atk-tgt': openAttack(A.atk.from, v); break;""",
"""    case 'atk-tgt': openAttack(A.atk.from, v); break;
    case 'atk-join': { const g = A.atk, c = st.cities[v]; if (!g) break; g.join = g.join || {};
      if (g.join[v] != null) delete g.join[v]; else g.join[v] = Math.min(c.troops, Math.max(D.balance.tasks.attack.minTroops, Math.round(c.troops * 0.6 / 100) * 100));
      openAttack(g.from); break; }""")
sub(""".actions.atkact { position:sticky;""",
""".hbl { display:flex; flex-direction:column; gap:6px; margin-bottom:10px; }
.hbrow .chip { width:100%; text-align:left; }
.hbrow .hbt { margin:4px 0 0 8px; }
.hbrow .hbt input { flex:1; }
.actions.atkact { position:sticky;""")

# ---- balance: defence a little weaker
i = s.index('window.__TQ_DATA__=') + len('window.__TQ_DATA__=')
d, n = json.JSONDecoder().raw_decode(s[i:])
C = d['balance']['combat']
assert C['defBreak'] == 0.55 and C['wallDiv'] == 1500
C['defBreak'] = 0.5; C['wallDiv'] = 2000
C['_v124'] = 'v1.24 (Nam): phòng thủ yếu đi một chút (thành vỡ khi mất 50% quân, trước 55%; tường 1.000 = +50%, trước +67%); người chơi được hợp binh từ các thành ta có đường đến thành địch'
d['balance']['version'] = 'v1.24'
s = s[:i] + json.dumps(d, ensure_ascii=False, separators=(',', ':')) + s[i + n:]
assert s.count("GAME_VER = '1.23'") == 1; s = s.replace("GAME_VER = '1.23'", "GAME_VER = '1.24'")
open(dst, 'w', encoding='utf-8').write(s)
