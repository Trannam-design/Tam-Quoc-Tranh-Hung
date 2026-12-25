v1.70 (2026-12-25): Nam's pictures for 10 more women + Quách Hòe portraits 9-14 + Thái Diễm icon.
Nam: "Lấy ảnh thái diễm 6 chân dung là icon, ngoài ra tôi đã bổ sung các nữ tướng, giờ đã có đủ, hãy tách ra, ghi lại tên file và up lên không cần hỏi"
- Women: Địch Tố O0983, Tả Phân O1138, Trương Ngọc Lan O1042, Trương Tinh Linh O1030, Trương Tinh Nguyệt O1031, Từ Lang O0853,
  Vân Anh O0978, Vương Đào O0757, Vương Duyệt O0768, Vương Nguyên Cơ O0767 (+ Quách Hòe O0242 portraits 9-14 from "cd 9..14").
- plan.py = which raw file became which portrait/battle (Nam's "cd"/"cđ" names kept; unnamed files: battlefield background = battle).
  Files marked * are sheets, cut by gsplit.py (white gutters) into panels; build.py writes the set, map.json = file -> new name (+ crop box).
- Built: python3 tools/women147.py index.html out.html 1.70 <set> --newdef <10 ids> --only <10 ids>,O0242
  then python3 tools/w170/post.py out.html out2.html "<TTN - Chân dung>" "<Thái Diễm - Chân dung 6>" <ids>
  (icons chest up; Trương Tinh Nguyệt's Icon file is a face close-up, so her icon is cut from her default portrait; FACE_POS for new portraits).
