# Nam 2026-12-28 "Tôi mới bổ sung ảnh, hãy update và ghi lại trong folder": new raw files appended after each woman's existing pictures
# (defaults unchanged). Numbers = index of the file in the folder's new files sorted by (name length, name), see build.py.
# Plain/indoor background = portrait (P), battlefield = battle (B). ('sheet', i) = file i cut into panels; panel numbers listed per kind.
# DUP = same bytes as another new file, not used.
PLAN = {
 'Bộ Luyện Sư': dict(P=[1,3,4,6,7,8,17,18,19,20,21,22,(23,[0,1])], B=[0,2,5,9,10,11,12,13,14,15,16,(23,[2])]),
 'Cam Phu Nhân': dict(P=[0,1,2,5,7], B=[3,4,6,8,9,10]),
 'Chân Đạo': dict(P=list(range(6,21)), B=[0,1,2,3,4,5]),
 'Chân Khương': dict(P=[0,1,2,3,4,5,12,13,14,15,16], B=[6,7,8,9,10,11]),
 'Chân Mật': dict(P=[0,1,2,3,4]+list(range(6,22)), B=[], DUP=[5]),
 'Chân Thoát': dict(P=list(range(8)), B=[]),
 'Chân Vinh': dict(P=[0,1,2,3,4], B=list(range(5,16))),
 'Công Tôn Nguyệt': dict(P=list(range(16)), B=[]),
 'Điêu Thiền': dict(P=list(range(16)), B=[], DUP=[16]),
 'Gia Cát Quả': dict(P=list(range(6)), B=[]),
 'Hà Hậu': dict(P=[0,1,(2,[0,1,2,3,4,5]),3,(4,[0,1,2,3,4,5]),5,6,7,8,9,10,11], B=[], DUP=[12]),
 'Hoa Man': dict(P=[0,1,2,3,4,5,6,7,8,9,10,11,12,14,15], B=[13]),
 'Hoàng Nguyệt Anh': dict(P=[1,2,3,5,6,8,9], B=[0,4,7,10]),
 'Ngô Quốc Thái': dict(P=[0,1,2], B=[3,4,5,6,7,8,(9,[0,1,2,3,4,5])]),
 'Phục Thọ': dict(P=[(1,[0,1]),(2,[0,1]),(3,[0,1]),(4,[0,1])], B=[0,(1,[2]),(2,[2]),(3,[2]),(4,[2])]),
 'Quan Ngân Bình': dict(P=[0,1,2,4,5,6,8,10], B=[3,7,9]),
 'Tào Hiến': dict(P=[0,1,2,3,4,5,6,7,12,14,15,17,18,19]+list(range(20,32)), B=[8,9,10,11,13,16]),
 'Tôn Lỗ Ban': dict(P=list(range(11)), B=[]),
 'Tôn Lỗ Dục': dict(P=list(range(7)), B=[]),
}
CUT = {'ed915584': [(0,0,591,887),(592,0,1180,887),(1182,0,1774,887)]}   # 3 panels side by side without white gutters
