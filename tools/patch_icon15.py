"""Nam 2026-12-28: officer icons about 1.5x bigger; the officer card shows how many
portrait / battle pictures there are ("Chân dung (5)").
Usage: python3 tools/patch_icon15.py in.html out.html"""
import sys
src, dst = sys.argv[1], sys.argv[2]
s = open(src, encoding='utf8').read()

def rep(a, b, n=1):
    global s
    c = s.count(a)
    assert c == n, (a[:80], c)
    s = s.replace(a, b)

# 1. counts on the officer card (Danh sách tướng) and on the full-picture tabs
rep("""${pic(p, 'Chân dung')}${pic(b, 'Chiến đấu')}""",
    """${pic(p, `Chân dung (${p ? artN(id, 'p') : 0})`)}${pic(b, `Chiến đấu (${b ? artN(id, 'b') : 0})`)}""")
rep("""${l}${artN(id, x) > 1 ? ` (${artN(id, x)})` : ''}</button>""",
    """${l} (${artN(id, x)})</button>""")

# 2. icons 1.5x in the officer lists (Tướng page, roster, city panel, pick lists)
CSS = """
/* Nam 2026-12-28: officer icons about 1.5x bigger */
.or2 { height: 86px; }
.or2.wd { min-height: 86px; }
.or2 .p { width: 78px; height: 78px; border-radius: 8px; }
.or2 { gap: 6px; }
.or2 .sts2 { gap: 3px; font-size: 13px; }
.or2 .sts2 em { padding: 1px 1.5px; }
.sec2.ol { padding-left: 7px; padding-right: 7px; }
.roster .rrow .pt { width: 66px; height: 66px; border-radius: 8px; }
.ocard { width: 100px; }
.ocard .pt { width: 88px; height: 88px; border-radius: 10px; }
#sheet .offstrip .ocard .pt { width: 68px !important; height: 68px !important; border-radius: 9px; }
.orow .pt { width: 48px; height: 48px; }
.orow.crow .pt { width: 45px; height: 45px; }
.orow.dpr .pt { width: 68px; height: 68px; }
.vs .pt.mid { width: 78px; height: 78px; }
.opt .pt { width: 68px; height: 68px; }
.faces .face { flex: 0 0 76px !important; width: 76px !important; }
.faces .face .p, .faces .face .more { width: 76px !important; height: 76px !important; }
.faces .face .fn { max-width: 76px; font-size: 12px; }
@media (max-width: 385px) { .or2 .p { width: 68px; height: 68px; } .or2 .sts2 { gap: 2px; font-size: 12.5px; } }
"""
i = s.rindex('</style>')
s = s[:i] + CSS + s[i:]
open(dst, 'w', encoding='utf8').write(s)
print('ok')
