# v1.74 plan (Nam 2026-12-26 "Update các ảnh nữ tướng mới"): raw files (uuid prefix) -> convention. P portraits, B battles, first = default.
# Plain/indoor background = portrait, battlefield background = battle. '*' = sheet cut into panels (gsplit, or CUT boxes below); [i,j] = only those panels.
PLAN = {
 'Hạ Hầu Lệnh Nữ': dict(P=['57eb3c40','5766d35f','660230a7','0acb0877','9526d309','9ad32770','b9d20400','1098a877*','e7d3d6ec*'],
                      B=['2ac728f3','2d8945ca','55d18cdb','618f8345','83124795','873de97f','ad885633','b0bece2c']),   # 618f8345 (1) = same bytes, skipped
 'Vương Lỗ Liên': dict(P=['0d72f3f0','16985b33','1a314a3d','24c8914a','2b46c803','445a17d6','4749fa6e','4dc5c9b8','51a8c7e5','5224cc07',
                        '7756964a','83ae304e','8a4e8600','9df7c263','acde7747','bc497fe9','c4b1f6d5','cc805648','fe61b9ef','94598996'],
                     B=['9c094867','1f7412bf','4174b91c','5868de8a','6391afc6','bb8f6ace','beb9e608','c5d6d9bd','84fe543f*']),
 'Nguyễn Thị': dict(P=['c353227b*[0]','47894cb6*','c353227b*[1,2,3,4,5,6,7]','e2c67df1*','f5f5dd05*'],
                  B=['6accd2a5*[0]','6accd2a5*[1,2,3,4,5,6,7]','e33b8a25*']),
}
CUT = {'1098a877': [(0,0,591,665),(591,0,1182,665),(0,665,591,1330),(591,665,1182,1330)]}   # 2x2 sheet without white gutters
