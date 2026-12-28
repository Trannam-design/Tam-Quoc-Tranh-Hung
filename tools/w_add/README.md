# Adding new pictures to women who already have sets (v1.86, 2026-12-28)
Nam added 274 files to 19 folders in New folder (3)\Nữ. New pictures are numbered after
each woman's existing ones, so defaults stay the same.
- plan.py: per folder, which new file (index in the sorted list of new files) is a portrait (P) or a battle picture (B);
  sheets are (index, [panels]); DUP = duplicates not used; CUT = hand boxes for one sheet.
- build.py in.html out.html <list.json> <staged root> <set dir>: writes art/fp, art/fb, art/b extras,
  updates ART_VAR / ART_FULL / ART_REV, writes the local set and map.json (folder, source file, panel, new name).
- Then tools/w174/post.py for FACE_POS and tools/patch_icon15.py (bigger icons, picture counts on the card).
