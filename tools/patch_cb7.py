"""v1.21 (Nam 2026-12-19 07:21, Sài Tang): the player's own attack ("Vào trận") could be called off by the computer's
scouting rule (combat.abortBelow, meant only for orders made at planning time): the city kept its troops, and the result
window then showed the losses of the PREVIOUS battle (st.lastBattle was not cleared). Now the player's immediate attack
always fights, and the result window shows only this battle.
Usage: python3 -I patch_cb7.py <in> <out>
"""
import sys
src, dst = sys.argv[1:3]
s = open(src, encoding='utf-8').read()
def sub(a, b):
    global s
    assert s.count(a) == 1, a[:60]; s = s.replace(a, b)
sub("  const fac = st.officers[ids[0]].fac, loser = st.cities[target].owner;\n  const line = resolveTask(D, st, ids[0]);",
    "  const fac = st.officers[ids[0]].fac, loser = st.cities[target].owner;\n"
    "  // v1.21: an order given by hand is fought now (no scouting pull-back), and the report shows only this battle\n"
    "  st.officers[ids[0]].task.now = true; st.lastBattle = null;\n"
    "  const line = resolveTask(D, st, ids[0]);")
assert s.count("GAME_VER = '1.20'") == 1; s = s.replace("GAME_VER = '1.20'", "GAME_VER = '1.21'")
s = s.replace('"version":"v1.20"', '"version":"v1.21"', 1)
open(dst, 'w', encoding='utf-8').write(s)
