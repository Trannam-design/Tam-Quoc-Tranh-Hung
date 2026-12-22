import sys
p=sys.argv[1]; s=open(p,encoding='utf8').read()
a=s.index('// v1.46 (Nam): tap a woman'); b=s.index("document.addEventListener('click', e => {\n  const im = e.target.closest?.('img')")
new = open('/tmp/w8/viewer.js',encoding='utf8').read()
s=s[:a]+new+s[b:]
o1="const m = /art\\/([pb])\\/(O\\d{4})\\.webp/.exec(im.getAttribute('src') || ''); if (!m || !A.D?.officers[m[2]]?.f) return;"
o2="e.preventDefault(); e.stopPropagation(); showArtFull(m[2], m[1]);"
assert s.count(o1)==1 and s.count(o2)==1
s=s.replace(o1,"const m = /art\\/([pb])\\/(O\\d{4})(?:_(\\d+))?\\.webp/.exec(im.getAttribute('src') || ''); if (!m || !A.D?.officers[m[2]]?.f) return;")
s=s.replace(o2,"e.preventDefault(); e.stopPropagation(); showArtFull(m[2], m[1], m[3] ? m[3] - 1 : 0);")
o="  const u = artUrl(oid, 'b') || artUrl(oid, 'p');\n  return `<div class=\"du-f ${side}\">"
assert s.count(o)==1
s=s.replace(o,"  const u = battleArt(oid, (A.atk?.target || '') + (A.atk?.from || '')) || artUrl(oid, 'p');\n  return `<div class=\"du-f ${side}\">")
css="#artfull .af-t button.on { background: #c9a24f; color: #2a160a; }"
assert s.count(css)==1
s=s.replace(css, css+"\n#artfull .af-a { position: absolute; top: 50%; transform: translateY(-50%); width: 44px; height: 64px; border: 0; border-radius: 8px; background: #0006; color: #ffe7b0; font: 700 34px serif; }\n#artfull .af-a.l { left: 6px; } #artfull .af-a.r { right: 6px; }\n#artfull .af-c { position: absolute; top: calc(env(safe-area-inset-top, 0px) + 34px); left: 0; right: 0; text-align: center; color: #ffe7b0cc; font: 600 14px sans-serif; pointer-events: none; }")
o="for (const [id, f] of Object.entries(ART_HAS)) for (const k of f) urls.push(new URL(`${ART_BASE}${k}/${id}.webp${ART_REV[id] ? '?v=' + ART_REV[id] : ''}`, location.href).href);"
assert s.count(o)==1
s=s.replace(o,o+"\n  for (const [id, [, nb]] of Object.entries(ART_VAR)) for (let n = 2; n <= nb; n++) urls.push(new URL(`${ART_BASE}b/${id}_${n}.webp${ART_REV[id] ? '?v=' + ART_REV[id] : ''}`, location.href).href);")
open(p,'w',encoding='utf8').write(s); print('ok')
