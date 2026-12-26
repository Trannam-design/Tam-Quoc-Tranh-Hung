v1.74 (2026-12-26): Nam "Update các ảnh nữ tướng mới, lấy ảnh Hoàng Nguyệt Anh chân dung 6 làm ảnh icon có ngực".
- New sets: Hạ Hầu Lệnh Nữ O0828 (15 portraits, 8 battles), Vương Lỗ Liên O0747 (20, 14), Nguyễn Thị O0607 (33, 16).
- plan.py = which raw file became which picture (indoor/plain background = portrait, battlefield = battle); sheets cut by ../w170/gsplit.py
  (two merged skinny panels split at the brightest column; CUT = hand boxes for a 2x2 sheet without gutters). map.json = file -> new name (+ crop box).
- Build: python3 tools/w174/build.py /tmp/w16/set
  python3 tools/women147.py index.html a.html 1.74 /tmp/w16/set --newdef O0828,O0747,O0607 --only O0828,O0747,O0607
  python3 tools/w174/post.py a.html b.html O0828,O0747,O0607   (FACE_POS)
  python3 tools/icons168.py b.html c.html   (PICK O0323 portrait 6; TOP: its chest icon is a full-width square from 20% down, the picture is a close-up)
- Hạ Hầu Lệnh Nữ "618f8345 (1).png" = same bytes as 618f8345.png, not used.
