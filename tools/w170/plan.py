# v1.70 plan: Nam's new folders -> convention. P = portraits (first = default), B = battles (first = default); sheets are cut into panels.
PLAN = {
 'Địch Tố': dict(P=['2','3','4','5','6','7','8*','9*'], B=['1','10','11*']),
 'Tả Phân': dict(P=['cd']+[f'cd {i}' for i in range(2,11)], B=['cđ']+[f'cđ {i}' for i in (2,3,4,5,6,7,8,10,11,12,13)]),
 'Trương Ngọc Lan': dict(P=['9c55f269','6b08a015','80bddbd6','c13f3c21','5c7b572c','9d95b73f','c3df81eb','c424ced5','c883fe39','cef99b7d','c9bc1145*','d8969c70*'],
                       B=['1572adfe','188c90cf','326df8db','5dffc525','ccd82b95']),
 'Trương Tinh Linh': dict(P=['cd']+[f'cd {i}' for i in (3,4,5,6,7,8,9,10,11,12,14)]+['Bộ cd*'], B=['bộ cđ*']),
 'Trương Tinh Nguyệt': dict(P=['chân dung','08ef41d2','0a2460b4','77825be6','78e570ea','9abcafba','a6be9d0e','c2bcbb8a','ed7249f0','f76dd72e'],
                          B=['cđ','cđ 2','223fa1cc','3bbbeea1','91a703b9','9bc9f072','bộ cđ*','f8e477a0*'], I='Icon'),
 'Từ Lang': dict(P=['cd 1']+[f'cd {i}' for i in (2,3,4,5,6,7,8,9,10,12,13)]+['cd*','cd 11*'], B=[f'cđ {i}' for i in range(2,12)]),
 'Vân Anh': dict(P=['73f815fe','0254becf','38c3105b','39f50b10','3a52653a','46595607','509d323b','5150404b','5b50c860','5eb5393c','68e55a17','6e8dcfda','845d0f57','866515a6','9424c437','9b18efda','cfae0ef6','d6193ed4','f7d03c3c'],
              B=['076b4634','062a4404','10d5c2d5','1f5e0bc9','78607792','926d6824','b22638ad','b691b439','ba945b17','c5a71b0a','e0430d48','eb1045e5','f5af2a20','425d6926*','fe31664e*']),
 'Vương Đào': dict(P=['bf874e04','30329ff4','378d2757','5d87d021','d0ca5070','27deac0b*','62507486*'],
                 B=['25a7ba70','65825967','804374ad','b1241411','ccdd5664','f0c8497b','f0dfc4d4','f699c8c0','7b803144*','b1c14cc2*','e054bc2d*']),
 'Vương Duyệt': dict(P=['9','11','12','13','14','17','18','19','20','21','111*','15*','16*'], B=['1','2','3','4','5','6','7','8']),
 'Vương Nguyên Cơ': dict(P=['1','2','3','4','5','6','7','20*'], B=['10','11','12','13','14','15','16','17','18','19','8','9','21*']),
}
