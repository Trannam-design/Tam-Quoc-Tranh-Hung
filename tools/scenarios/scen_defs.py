# Scenario definitions, checked against history (Tam quốc chí / Tư trị thông giám).
# factions: key, name, ruler, capital, cities (game city keys). officers: name -> (faction key | 'free' | 'future', city).
# Officers not listed keep the source placement (scenarios47), mapped to our 37 cities.

# cities missing from our 37-city map -> nearest kept city
CITYMAP = {
    '*': {'xiaopei': 'xiapi', 'runan': 'xuchang', 'xinye': 'xiangyang', 'lujiang': 'chaisang',
          'guiyang': 'lingling', 'hongnong': 'luoyang', 'guangling': 'xiapi', 'shangdang': 'jinyang',
          'yongan': 'jiangzhou', 'shangyong': 'hanzhong', 'jiaozhi': 'jiangzhou'},
    'S200': {'guangling': 'shouchun'},
}
# consorts kept out of scenarios (same as S190) and the Han emperor
EXCLUDE = {'O0014', 'O0136', 'O0309', 'O0802', 'O0897', 'O1135', 'O1380'}
# consorts and court ladies: never faction officers; placed tại dã where the source makes them active
CONSORT = {'O0021', 'O0042', 'O0044', 'O0051', 'O0133', 'O0193', 'O0427', 'O0578', 'O0579', 'O0688', 'O0695', 'O0711', 'O0963', 'O1072'}

# death years fixed to history (Nam's rule; game data had RTK-style later years)
DEATH_FIX = {'Mã Siêu': 222, 'Hoàng Trung': 220, 'Thái Sử Từ': 206}

C = {'tao': '#2f6fd6', 'luu': '#2e9e4f', 'ton': '#d33b2c', 'vien': '#d9b42a', 'bieu': '#2aa3a3',
     'chuong': '#8aa62c', 'lo': '#c9a0dc', 'ma': '#8c5a3c', 'han': 'hsl(263,45%,55%)', 'cong': 'hsl(328,45%,55%)'}

SCEN = {}

SCEN['S200'] = {
    'name': 'Quan Độ quyết chiến', 'start': (200, 1),
    'desc': ('Đầu năm Kiến An thứ năm. Viên Thiệu đã diệt Công Tôn Toản, chiếm trọn bốn châu Hà Bắc, '
             'dốc đại quân xuống phía nam. Tào Tháo giữ Hứa Xương, phụng Thiên tử. Lưu Bị vừa giết Xa Trụ, '
             'phản Tào, giữ Từ Châu. Ở Giang Đông, Tôn Sách đang ở đỉnh cao; ở Kinh Châu, Trương Tiện nổi dậy chống Lưu Biểu.'),
    'factions': [
        {'key': 'vien', 'name': 'Viên Thiệu', 'ruler': 'Viên Thiệu', 'capital': 'ye', 'color': C['vien'],
         'cities': ['ye', 'nanpi', 'ji', 'beiping', 'pingyuan', 'beihai', 'jinyang']},
        {'key': 'tao', 'name': 'Tào Tháo', 'ruler': 'Tào Tháo', 'capital': 'xuchang', 'color': C['tao'],
         'cities': ['xuchang', 'chenliu', 'puyang', 'luoyang', 'wan', 'changan', 'shouchun']},
        {'key': 'luu', 'name': 'Lưu Bị', 'ruler': 'Lưu Bị', 'capital': 'xiapi', 'color': C['luu'], 'cities': ['xiapi']},
        {'key': 'ton', 'name': 'Tôn Sách', 'ruler': 'Tôn Sách', 'capital': 'jianye', 'color': C['ton'],
         'cities': ['wu', 'jianye', 'kuaiji', 'chaisang']},
        {'key': 'bieu', 'name': 'Lưu Biểu', 'ruler': 'Lưu Biểu', 'capital': 'xiangyang', 'color': C['bieu'],
         'cities': ['xiangyang', 'jiangling', 'jiangxia', 'wuling']},
        {'key': 'tien', 'name': 'Trương Tiện', 'ruler': 'Trương Tiện', 'capital': 'changsha', 'color': 'hsl(20,45%,55%)',
         'cities': ['changsha', 'lingling']},
        {'key': 'chuong', 'name': 'Lưu Chương', 'ruler': 'Lưu Chương', 'capital': 'chengdu', 'color': C['chuong'],
         'cities': ['chengdu', 'zitong', 'jiangzhou']},
        {'key': 'lo', 'name': 'Trương Lỗ', 'ruler': 'Trương Lỗ', 'capital': 'hanzhong', 'color': C['lo'], 'cities': ['hanzhong']},
        {'key': 'ma', 'name': 'Mã Đằng', 'ruler': 'Mã Đằng', 'capital': 'wuwei', 'color': C['ma'], 'cities': ['wuwei', 'anding']},
        {'key': 'han', 'name': 'Hàn Toại', 'ruler': 'Hàn Toại', 'capital': 'jincheng', 'color': C['han'], 'cities': ['jincheng', 'tianshui']},
        {'key': 'cong', 'name': 'Công Tôn Độ', 'ruler': 'Công Tôn Độ', 'capital': 'xiangping', 'color': C['cong'], 'cities': ['xiangping']},
    ],
    # Yuan Shao's southern army (about 100k) and Cao's front at Guandu (between Chenliu and Xuchang)
    'cityMul': {'ye': 2.0, 'pingyuan': 1.4, 'chenliu': 1.6, 'xuchang': 1.2, 'jianye': 1.2, 'wu': 1.6, 'xiapi': 1.6},
    'officers': {
        # Liu Bei in Xu province before Cao's attack (1st month of 200)
        'Lưu Bị': ('luu', 'xiapi'), 'Quan Vũ': ('luu', 'xiapi'), 'Trương Phi': ('luu', 'xiapi'),
        'Mi Trúc': ('luu', 'xiapi'), 'Mi Phương': ('luu', 'xiapi'), 'Tôn Càn': ('luu', 'xiapi'),
        'Giản Ung': ('luu', 'xiapi'), 'Trần Đáo': ('luu', 'xiapi'), 'Cam Mai': ('free', 'xiapi'),
        # Cao's men placed in Xiaopei/Guangling/Runan/Hongnong
        'Tào Nhân': ('tao', 'xuchang'), 'Trần Quần': ('tao', 'xuchang'), 'Mãn Sủng': ('tao', 'xuchang'),
        'Khổng Dung': ('tao', 'xuchang'), 'Lưu Phức': ('tao', 'shouchun'), 'Trần Đăng': ('tao', 'shouchun'),
        'Trần Kiểu': ('tao', 'shouchun'), 'Trần Khuê': ('tao', 'shouchun'), 'Tang Bá': ('tao', 'puyang'),
        'Đổng Chiêu': ('tao', 'luoyang'), 'Lương Tập': ('tao', 'luoyang'),
        # Changsha rising (198-201): Zhang Xian with Lingling
        'Trương Tiện': ('tien', 'changsha'), 'Hoàng Trung': ('bieu', 'xiangyang'),
        'Hàn Huyền': ('free', 'changsha'), 'Lưu Độ': ('free', 'lingling'), 'Lưu Hiền': ('free', 'lingling'),
        'Hình Đạo Vinh': ('tien', 'lingling'), 'Kim Toàn': ('bieu', 'wuling'), 'Kim Y': ('bieu', 'wuling'),
        'Củng Chí': ('bieu', 'wuling'), 'Tuân Thầm': ('vien', 'nanpi'), 'Triệu Phạm': ('free', 'lingling'),
        'Văn Sính': ('bieu', 'xiangyang'), 'Lý Nghiêm': ('bieu', 'jiangling'),
        'Đặng Chi': ('free', 'chengdu'), 'Từ Thứ': ('free', 'xiangyang'), 'Hoàng Nguyệt Anh': ('free', 'xiangyang'),
        'Lôi Bạc': ('free', 'shouchun'), 'Trần Lan': ('free', 'shouchun'),
        'Lỗ Túc': ('free', 'chaisang'), 'Gia Cát Cẩn': ('free', 'wu'), 'Bộ Chất': ('free', 'wu'), 'Từ Thịnh': ('free', 'wu'), 'Triệu Vân': ('free', 'ye'),
    },
}

SCEN['S208'] = {
    'name': 'Hỏa thiêu Xích Bích', 'start': (208, 10),
    'deadThisYear': ['Lưu Biểu', 'Hoàng Tổ', 'Khổng Dung'],
    'desc': ('Mùa thu năm Kiến An thứ mười ba. Lưu Biểu mất, Lưu Tông dâng Kinh Châu, Tào Tháo chiếm Tương Dương, '
             'Giang Lăng, đem hơn hai mươi vạn quân xuôi Trường Giang. Lưu Bị thua ở Trường Bản, cùng Lưu Kỳ lui về Giang Hạ. '
             'Gia Cát Lượng sang Sài Tang thuyết Tôn Quyền liên minh chống Tào.'),
    'factions': [
        {'key': 'tao', 'name': 'Tào Tháo', 'ruler': 'Tào Tháo', 'capital': 'ye', 'color': C['tao'],
         'cities': ['ye', 'nanpi', 'ji', 'beiping', 'pingyuan', 'beihai', 'jinyang', 'puyang', 'chenliu', 'xuchang',
                    'luoyang', 'wan', 'changan', 'xiapi', 'shouchun', 'xiangyang', 'jiangling']},
        {'key': 'luu', 'name': 'Lưu Bị', 'ruler': 'Lưu Bị', 'capital': 'jiangxia', 'color': C['luu'], 'cities': ['jiangxia']},
        {'key': 'ton', 'name': 'Tôn Quyền', 'ruler': 'Tôn Quyền', 'capital': 'jianye', 'color': C['ton'],
         'cities': ['jianye', 'wu', 'kuaiji', 'chaisang']},
        {'key': 'huyen', 'name': 'Hàn Huyền', 'ruler': 'Hàn Huyền', 'capital': 'changsha', 'color': 'hsl(20,45%,55%)', 'cities': ['changsha']},
        {'key': 'toan', 'name': 'Kim Toàn', 'ruler': 'Kim Toàn', 'capital': 'wuling', 'color': 'hsl(250,45%,55%)', 'cities': ['wuling']},
        {'key': 'do', 'name': 'Lưu Độ', 'ruler': 'Lưu Độ', 'capital': 'lingling', 'color': 'hsl(28,45%,55%)', 'cities': ['lingling']},
        {'key': 'chuong', 'name': 'Lưu Chương', 'ruler': 'Lưu Chương', 'capital': 'chengdu', 'color': C['chuong'],
         'cities': ['chengdu', 'zitong', 'jiangzhou']},
        {'key': 'lo', 'name': 'Trương Lỗ', 'ruler': 'Trương Lỗ', 'capital': 'hanzhong', 'color': C['lo'], 'cities': ['hanzhong']},
        {'key': 'ma', 'name': 'Mã Siêu', 'ruler': 'Mã Siêu', 'capital': 'wuwei', 'color': C['ma'], 'cities': ['wuwei', 'anding']},
        {'key': 'han', 'name': 'Hàn Toại', 'ruler': 'Hàn Toại', 'capital': 'jincheng', 'color': C['han'], 'cities': ['jincheng', 'tianshui']},
        {'key': 'cong', 'name': 'Công Tôn Khang', 'ruler': 'Công Tôn Khang', 'capital': 'xiangping', 'color': C['cong'], 'cities': ['xiangping']},
    ],
    'cityMul': {'jiangling': 3.0, 'xiangyang': 1.8, 'chaisang': 2.0, 'jiangxia': 1.5, 'ye': 1.3, 'xuchang': 1.2},
    'officers': {
        'Tào Tháo': ('tao', 'jiangling'),
        # Ma Teng went to court in 208; Ma Chao leads the army
        'Mã Siêu': ('ma', 'wuwei'), 'Mã Đằng': ('tao', 'ye'), 'Mã Hưu': ('tao', 'ye'), 'Mã Thiết': ('tao', 'ye'),
        # Liu Bei at Xiakou with Liu Qi
        'Lưu Bị': ('luu', 'jiangxia'), 'Lưu Kỳ': ('luu', 'jiangxia'), 'Gia Cát Lượng': ('luu', 'jiangxia'),
        'Quan Vũ': ('luu', 'jiangxia'), 'Trương Phi': ('luu', 'jiangxia'), 'Triệu Vân': ('luu', 'jiangxia'),
        'Mi Trúc': ('luu', 'jiangxia'), 'Mi Phương': ('luu', 'jiangxia'), 'Tôn Càn': ('luu', 'jiangxia'),
        'Giản Ung': ('luu', 'jiangxia'), 'Y Tịch': ('luu', 'jiangxia'), 'Lưu Phong': ('luu', 'jiangxia'),
        'Quan Bình': ('luu', 'jiangxia'), 'Trần Đáo': ('luu', 'jiangxia'), 'Hoắc Tuấn': ('luu', 'jiangxia'),
        'Cam Mai': ('free', 'jiangxia'),
        # Jing officers who went over to Cao with Liu Cong
        'Lưu Tông': ('tao', 'xiangyang'), 'Khoái Việt': ('tao', 'xiangyang'), 'Khoái Lương': ('tao', 'xiangyang'),
        'Thái Mạo': ('tao', 'jiangling'), 'Trương Doãn': ('tao', 'jiangling'), 'Văn Sính': ('tao', 'xiangyang'),
        'Vương Xán': ('tao', 'xiangyang'), 'Từ Thứ': ('tao', 'jiangling'), 'Lý Nghiêm': ('chuong', 'chengdu'),
        'Hoàng Trung': ('huyen', 'changsha'), 'Ngụy Diên': ('huyen', 'changsha'),
        'Triệu Phạm': ('free', 'lingling'), 'Hình Đạo Vinh': ('do', 'lingling'), 'Lưu Hiền': ('do', 'lingling'),
        'Bàng Thống': ('free', 'jiangling'), 'Mã Lương': ('free', 'xiangyang'), 'Mã Tắc': ('free', 'xiangyang'),
        'Bàng Đức': ('ma', 'wuwei'), 'Mã Đái': ('ma', 'anding'), 'Dương Thu': ('han', 'tianshui'), 'Thành Công Anh': ('han', 'tianshui'), 'Mã Vân Lộc': ('ma', 'wuwei'),
        'Hoàng Nguyệt Anh': ('free', 'jiangxia'),
        'Cam Ninh': ('ton', 'chaisang'), 'Tôn Quyền': ('ton', 'chaisang'), 'Chu Du': ('ton', 'chaisang'),
        'Lỗ Túc': ('ton', 'chaisang'), 'Trình Phổ': ('ton', 'chaisang'), 'Hoàng Cái': ('ton', 'chaisang'),
        'Gia Cát Cẩn': ('ton', 'wu'), 'Lục Tốn': ('ton', 'wu'), 'Bộ Chất': ('ton', 'wu'), 'Từ Thịnh': ('ton', 'jianye'),
    },
}

SCEN['S219'] = {
    'name': 'Uy chấn Hoa Hạ', 'start': (219, 7),
    'desc': ('Mùa thu năm Kiến An thứ hai mươi bốn. Lưu Bị vừa thắng Tào ở Hán Trung, xưng Hán Trung vương. '
             'Quan Vũ từ Giang Lăng bắc tiến vây Phàn Thành, Tào Nhân cố thủ; Vu Cấm, Bàng Đức dẫn bảy quân đến cứu. '
             'Tôn Quyền ngoài mặt giao hảo, nhưng Lữ Mông đã ngầm tính đánh úp Kinh Châu.'),
    'factions': [
        {'key': 'tao', 'name': 'Tào Tháo', 'ruler': 'Tào Tháo', 'capital': 'ye', 'color': C['tao'],
         'cities': ['ye', 'nanpi', 'ji', 'beiping', 'pingyuan', 'beihai', 'jinyang', 'puyang', 'chenliu', 'xuchang',
                    'luoyang', 'wan', 'changan', 'xiapi', 'shouchun', 'xiangyang', 'tianshui', 'anding', 'wuwei', 'jincheng']},
        {'key': 'luu', 'name': 'Lưu Bị', 'ruler': 'Lưu Bị', 'capital': 'chengdu', 'color': C['luu'],
         'cities': ['chengdu', 'zitong', 'jiangzhou', 'hanzhong', 'jianning', 'yongchang', 'jiangling', 'wuling', 'lingling']},
        {'key': 'ton', 'name': 'Tôn Quyền', 'ruler': 'Tôn Quyền', 'capital': 'jianye', 'color': C['ton'],
         'cities': ['jianye', 'wu', 'kuaiji', 'chaisang', 'jiangxia', 'changsha']},
        {'key': 'cong', 'name': 'Công Tôn Cung', 'ruler': 'Công Tôn Cung', 'capital': 'xiangping', 'color': C['cong'], 'cities': ['xiangping']},
    ],
    'deadThisYear': ['Hạ Hầu Uyên'],
    'cityMul': {'jiangling': 2.5, 'xiangyang': 2.0, 'wan': 1.5, 'hanzhong': 1.8, 'changan': 1.5, 'shouchun': 1.5, 'jiangxia': 1.5},
    'officers': {
        'Tào Tháo': ('tao', 'changan'),
        'Quan Vũ': ('luu', 'jiangling'), 'Quan Bình': ('luu', 'jiangling'), 'Liêu Hóa': ('luu', 'jiangling'),
        'Mi Phương': ('luu', 'jiangling'), 'Chu Thương': ('luu', 'jiangling'),
        'Lưu Phong': ('luu', 'hanzhong'), 'Mạnh Đạt': ('luu', 'hanzhong'), 'Ngụy Diên': ('luu', 'hanzhong'),
        'Tào Nhân': ('tao', 'xiangyang'), 'Vu Cấm': ('tao', 'xiangyang'), 'Bàng Đức': ('tao', 'xiangyang'),
        'Mãn Sủng': ('tao', 'xiangyang'), 'Từ Hoảng': ('tao', 'wan'), 'Trương Liêu': ('tao', 'shouchun'),
        'Lữ Mông': ('ton', 'jiangxia'), 'Lục Tốn': ('ton', 'jiangxia'), 'Tôn Quyền': ('ton', 'jianye'),
        'Hoàng Trung': ('luu', 'chengdu'), 'Tôn Càn': ('luu', 'chengdu'), 'Y Tịch': ('luu', 'chengdu'),
        'Tưởng Uyển': ('luu', 'chengdu'), 'Nghiêm Nhan': ('luu', 'jiangzhou'), 'Phan Tuấn': ('luu', 'jiangling'),
        'Mã Tắc': ('luu', 'chengdu'), 'Lữ Khải': ('luu', 'yongchang'), 'Lưu Chương': ('free', 'jiangling'),
        'Ung Khải': ('free', 'jianning'), 'Cao Định': ('free', 'jianning'), 'Chu Bao': ('free', 'jianning'),
        'Trương Cáp': ('tao', 'changan'), 'Lưu Diệp': ('tao', 'ye'), 'Dương Tu': ('tao', 'changan'),
        'Hạ Hầu Thượng': ('tao', 'wan'), 'Tô Tắc': ('tao', 'jincheng'), 'Thành Công Anh': ('tao', 'jincheng'), 'Trương Ký': ('tao', 'wuwei'),
        'Cam Ninh': ('ton', 'jiangxia'), 'Lăng Thống': ('ton', 'chaisang'),
        'Sĩ Nhiếp': ('ton', 'changsha'), 'Sĩ Huy': ('ton', 'changsha'),
    },
}

SCEN['S221'] = {
    'name': 'Tam phân thiên hạ', 'start': (221, 7), 'base': 'S219', 'inherit': 'S219',
    'desc': ('Năm 221. Tào Phi đã phế Hán, xưng đế ở Lạc Dương. Lưu Bị lên ngôi ở Thành Đô, nối nghiệp nhà Hán. '
             'Quan Vũ đã mất, Kinh Châu về tay Đông Ngô; Trương Phi vừa bị bộ hạ hại. Lưu Bị dốc quân Thục '
             'đông chinh báo thù; Tôn Quyền dời đô về Vũ Xương, giao Lục Tốn chống giữ, đồng thời xưng thần với Ngụy.'),
    'factions': [
        {'key': 'nguy', 'name': 'Tào Phi', 'ruler': 'Tào Phi', 'srcRuler': 'Tào Tháo', 'capital': 'luoyang', 'color': C['tao'],
         'cities': ['ye', 'nanpi', 'ji', 'beiping', 'pingyuan', 'beihai', 'jinyang', 'puyang', 'chenliu', 'xuchang',
                    'luoyang', 'wan', 'changan', 'xiapi', 'shouchun', 'xiangyang', 'tianshui', 'anding', 'wuwei', 'jincheng']},
        {'key': 'thuc', 'name': 'Lưu Bị', 'ruler': 'Lưu Bị', 'capital': 'chengdu', 'color': C['luu'],
         'cities': ['chengdu', 'zitong', 'jiangzhou', 'hanzhong', 'jianning', 'yongchang']},
        {'key': 'ngo', 'name': 'Tôn Quyền', 'ruler': 'Tôn Quyền', 'capital': 'jiangxia', 'color': C['ton'],
         'cities': ['jiangxia', 'jianye', 'wu', 'kuaiji', 'chaisang', 'changsha', 'jiangling', 'wuling', 'lingling']},
        {'key': 'cong', 'name': 'Công Tôn Cung', 'ruler': 'Công Tôn Cung', 'capital': 'xiangping', 'color': C['cong'], 'cities': ['xiangping']},
    ],
    'deadThisYear': ['Trương Phi'],
    'cityMul': {'jiangzhou': 3.0, 'jiangling': 2.0, 'jiangxia': 1.5, 'hanzhong': 1.5, 'luoyang': 1.5, 'xiangyang': 1.5, 'shouchun': 1.5},
    'officers': {
        'Lưu Bị': ('thuc', 'jiangzhou'), 'Hoàng Quyền': ('thuc', 'jiangzhou'), 'Mã Lương': ('thuc', 'jiangzhou'),
        'Quan Hưng': ('thuc', 'jiangzhou'), 'Trương Bao': ('thuc', 'jiangzhou'), 'Triệu Vân': ('thuc', 'jiangzhou'),
        'Hoàng Trung': ('thuc', 'jiangzhou'),
        'Gia Cát Lượng': ('thuc', 'chengdu'), 'Lý Nghiêm': ('thuc', 'chengdu'), 'Mã Siêu': ('thuc', 'zitong'),
        'Ngụy Diên': ('thuc', 'hanzhong'), 'Lý Khôi': ('thuc', 'jianning'), 'Lữ Khải': ('thuc', 'yongchang'),
        'Tào Phi': ('nguy', 'luoyang'), 'Mạnh Đạt': ('nguy', 'xiangyang'), 'Vu Cấm': ('free', 'jianye'),
        'Mi Phương': ('ngo', 'jiangling'), 'Phó Sĩ Nhân': ('ngo', 'jiangling'),
        'Tôn Quyền': ('ngo', 'jiangxia'), 'Lục Tốn': ('ngo', 'jiangling'), 'Tôn Hoàn': ('ngo', 'jiangling'),
        'Chu Nhiên': ('ngo', 'jiangling'), 'Phan Chương': ('ngo', 'jiangling'), 'Hàn Đương': ('ngo', 'jiangling'),
        'Từ Thịnh': ('ngo', 'jiangling'), 'Gia Cát Cẩn': ('ngo', 'jiangling'), 'Bộ Chất': ('ngo', 'changsha'),
        'Sĩ Nhiếp': ('ngo', 'changsha'), 'Sĩ Huy': ('ngo', 'changsha'), 'Sa Ma Kha': ('free', 'wuling'),
        'Ung Khải': ('free', 'jianning'), 'Cao Định': ('free', 'jianning'), 'Chu Bao': ('free', 'jianning'),
        'Liêu Hóa': ('thuc', 'jiangzhou'), 'Phan Tuấn': ('ngo', 'wuling'), 'Lưu Hiền': ('free', 'lingling'),
        'Tào Duệ': ('nguy', 'luoyang'), 'Lưu Thiện': ('thuc', 'chengdu'), 'Cam Mai': ('free', 'chengdu'),
        'Hạ Hầu Thượng': ('nguy', 'xiangyang'), 'Trương Cáp': ('nguy', 'changan'), 'Lưu Diệp': ('nguy', 'luoyang'),
        'Tô Tắc': ('nguy', 'jincheng'), 'Trương Ký': ('nguy', 'wuwei'), 'Cam Ninh': ('ngo', 'jiangling'),
        'Lăng Thống': ('ngo', 'chaisang'), 'Tôn Càn': ('thuc', 'chengdu'), 'Y Tịch': ('thuc', 'chengdu'),
        'Tưởng Uyển': ('thuc', 'chengdu'), 'Nghiêm Nhan': ('thuc', 'jiangzhou'), 'Mã Tắc': ('thuc', 'chengdu'),
        'Bào Tam Nương': ('thuc', 'chengdu'), 'Quan Sách': ('thuc', 'jiangzhou'), 'Củng Chí': ('free', 'wuling'),
    },
}

MAN = ['Mạnh Hoạch', 'Ung Khải', 'Cao Định', 'Chu Bao', 'Mạnh Ưu', 'Chúc Dung', 'Ngột Đột Cốt', 'Mộc Lộc Đại Vương',
       'Đóa Tư Đại Vương', 'A Hội Nam', 'Đổng Đồ Na', 'Kim Hoàn Tam Kết', 'Mang Nha Trường', 'Đới Lai Động Chủ',
       'Ngạc Hoán', 'Hề Nê', 'Thổ An', 'Hoa Man']

SCEN['S225'] = {
    'name': 'Thất cầm Mạnh Hoạch', 'start': (225, 3), 'base': 'S227', 'inherit': 'S221',
    'desc': ('Mùa xuân năm Kiến Hưng thứ ba. Lưu Bị đã mất ở Bạch Đế, Lưu Thiện nối ngôi, mọi việc giao cho thừa tướng '
             'Gia Cát Lượng. Nam Trung nổi loạn: Ung Khải giết thái thú, Cao Định, Chu Bao hưởng ứng, Mạnh Hoạch được '
             'các bộ Man tôn làm chủ. Gia Cát Lượng đã giảng hòa với Đông Ngô, tự dẫn quân nam chinh, quyết thu phục lòng người.'),
    'factions': [
        {'key': 'nguy', 'name': 'Tào Phi', 'ruler': 'Tào Phi', 'srcRuler': 'Tào Duệ', 'capital': 'luoyang', 'color': C['tao'],
         'cities': ['ye', 'nanpi', 'ji', 'beiping', 'pingyuan', 'beihai', 'jinyang', 'puyang', 'chenliu', 'xuchang',
                    'luoyang', 'wan', 'changan', 'xiapi', 'shouchun', 'xiangyang', 'tianshui', 'anding', 'wuwei', 'jincheng']},
        {'key': 'thuc', 'name': 'Lưu Thiện', 'ruler': 'Lưu Thiện', 'capital': 'chengdu', 'color': C['luu'],
         'cities': ['chengdu', 'zitong', 'jiangzhou', 'hanzhong', 'yongchang']},
        {'key': 'man', 'name': 'Mạnh Hoạch', 'ruler': 'Mạnh Hoạch', 'capital': 'jianning', 'color': '#b5651d',
         'cities': ['jianning', 'yunnan']},
        {'key': 'ngo', 'name': 'Tôn Quyền', 'ruler': 'Tôn Quyền', 'capital': 'jiangxia', 'color': C['ton'],
         'cities': ['jiangxia', 'jianye', 'wu', 'kuaiji', 'chaisang', 'changsha', 'jiangling', 'wuling', 'lingling']},
        {'key': 'cong', 'name': 'Công Tôn Cung', 'ruler': 'Công Tôn Cung', 'srcRuler': 'Công Tôn Uyên', 'capital': 'xiangping', 'color': C['cong'], 'cities': ['xiangping']},
    ],
    'cityMul': {'chengdu': 1.5, 'jianning': 2.0, 'yunnan': 1.8},
    'officers': dict([(n, ('man', 'yunnan' if n in ('Mộc Lộc Đại Vương', 'Ngột Đột Cốt', 'Đóa Tư Đại Vương', 'Đới Lai Động Chủ', 'Hoa Man') else 'jianning')) for n in MAN] + [
        ('Dương Phong', ('free', 'jianning')),
        ('Gia Cát Lượng', ('thuc', 'chengdu')), ('Lưu Thiện', ('thuc', 'chengdu')), ('Triệu Vân', ('thuc', 'chengdu')),
        ('O0529', ('thuc', 'chengdu')), ('Vương Bình', ('thuc', 'chengdu')), ('Mã Tắc', ('thuc', 'chengdu')),
        ('Quan Sách', ('thuc', 'chengdu')), ('Trương Dực', ('thuc', 'chengdu')), ('Lý Khôi', ('thuc', 'yongchang')),
        ('Lữ Khải', ('thuc', 'yongchang')), ('Vương Kháng', ('thuc', 'yongchang')), ('Lý Nghiêm', ('thuc', 'jiangzhou')),
        ('Ngụy Diên', ('thuc', 'hanzhong')), ('Tào Phi', ('nguy', 'luoyang')), ('Tôn Quyền', ('ngo', 'jiangxia')),
        ('Lục Tốn', ('ngo', 'jiangxia')), ('Hoàng Quyền', ('nguy', 'luoyang')), ('Hứa Chử', ('nguy', 'luoyang')),
        ('Thường Lâm', ('nguy', 'luoyang')), ('Điền Dự', ('nguy', 'beiping')), ('Từ Mạc', ('nguy', 'wuwei')),
        ('Dương Phụ', ('nguy', 'jincheng')), ('Chu Thái', ('ngo', 'jianye')), ('Lưu Cơ', ('ngo', 'wu')),
        ('Giản Ung', ('thuc', 'chengdu')), ('Tần Mật', ('thuc', 'chengdu')), ('Mã Vân Lộc', ('thuc', 'chengdu')),
    ]),
}

SCEN['S228'] = {
    'name': 'Lục xuất Kỳ Sơn', 'start': (228, 1), 'base': 'S227', 'inherit': 'S225',
    'desc': ('Mùa xuân năm Kiến Hưng thứ sáu. Nam Trung đã yên, Gia Cát Lượng dâng Xuất sư biểu, đóng đại quân ở Hán Trung, '
             'giương thanh thế đánh Mi Thành rồi bất ngờ ra Kỳ Sơn. Ngụy đế Tào Duệ mới lên ngôi, Tư Mã Ý vừa dẹp Mạnh Đạt ở Tân Thành. '
             'Đông Ngô Tôn Quyền đóng ở Vũ Xương, chờ thời đánh Tào Hưu.'),
    'deadThisYear': ['Mạnh Đạt'],
    'factions': [
        {'key': 'nguy', 'name': 'Tào Duệ', 'ruler': 'Tào Duệ', 'capital': 'luoyang', 'color': C['tao'],
         'cities': ['ye', 'nanpi', 'ji', 'beiping', 'pingyuan', 'beihai', 'jinyang', 'puyang', 'chenliu', 'xuchang',
                    'luoyang', 'wan', 'changan', 'xiapi', 'shouchun', 'xiangyang', 'tianshui', 'anding', 'wuwei', 'jincheng']},
        {'key': 'thuc', 'name': 'Lưu Thiện', 'ruler': 'Lưu Thiện', 'capital': 'chengdu', 'color': C['luu'],
         'cities': ['chengdu', 'zitong', 'jiangzhou', 'hanzhong', 'yongchang', 'jianning', 'yunnan']},
        {'key': 'ngo', 'name': 'Tôn Quyền', 'ruler': 'Tôn Quyền', 'capital': 'jiangxia', 'color': C['ton'],
         'cities': ['jiangxia', 'jianye', 'wu', 'kuaiji', 'chaisang', 'changsha', 'jiangling', 'wuling', 'lingling']},
        {'key': 'cong', 'name': 'Công Tôn Cung', 'ruler': 'Công Tôn Cung', 'srcRuler': 'Công Tôn Uyên', 'capital': 'xiangping',
         'color': C['cong'], 'cities': ['xiangping']},
    ],
    'cityMul': {'hanzhong': 3.0, 'changan': 2.0, 'tianshui': 1.3, 'wan': 1.5, 'jiangxia': 1.5, 'shouchun': 1.5},
    'officers': dict([(n, ('free', 'yunnan' if n in ('Mộc Lộc Đại Vương', 'Ngột Đột Cốt', 'Đóa Tư Đại Vương', 'Đới Lai Động Chủ') else 'jianning')) for n in MAN] + [
        ('Mạnh Hoạch', ('thuc', 'chengdu')), ('Hoa Man', ('free', 'chengdu')),
        ('Lưu Thiện', ('thuc', 'chengdu')), ('Gia Cát Lượng', ('thuc', 'hanzhong')), ('Triệu Vân', ('thuc', 'hanzhong')),
        ('Mã Tắc', ('thuc', 'hanzhong')), ('Vương Bình', ('thuc', 'hanzhong')), ('Đặng Chi', ('thuc', 'hanzhong')),
        ('Dương Nghi', ('thuc', 'hanzhong')), ('Quan Hưng', ('thuc', 'hanzhong')), ('Trương Bao', ('thuc', 'hanzhong')),
        ('Lý Khôi', ('thuc', 'jianning')), ('O0529', ('thuc', 'jianning')), ('Trương Dực', ('thuc', 'yunnan')),
        ('Vương Kháng', ('thuc', 'yongchang')), ('Tào Duệ', ('nguy', 'luoyang')), ('Tư Mã Ý', ('nguy', 'wan')),
        ('Tào Chân', ('nguy', 'changan')), ('Trương Cáp', ('nguy', 'luoyang')), ('Khương Duy', ('nguy', 'tianshui')),
        ('Tào Hưu', ('nguy', 'shouchun')), ('Lục Tốn', ('ngo', 'jiangxia')), ('Tôn Càn', ('thuc', 'chengdu')),
        ('Phan Tuấn', ('ngo', 'wuling')), ('Hứa Chử', ('nguy', 'luoyang')),
    ]),
}

SCEN['S184'] = {
    'name': 'Hoàng Cân loạn thế', 'start': (184, 3), 'base': 'S184',
    'desc': ('Năm Trung Bình thứ nhất. "Trời xanh đã chết, trời vàng sẽ lên": Trương Giác cùng hai em Trương Bảo, Trương Lương '
             'phất cờ khăn vàng, mấy chục vạn tín đồ khắp Ký, Dự, Duyện, Kinh nổi dậy. Đại tướng quân Hà Tiến trấn kinh sư, '
             'Hoàng Phủ Tung, Chu Tuấn, Lư Thực chia đường đánh dẹp; hào kiệt như Tào Tháo, Tôn Kiên, Lưu Bị nhân đó lập công.'),
    'factions': [
        {'key': 'trieu', 'name': 'Hà Tiến', 'ruler': 'Hà Tiến', 'capital': 'luoyang', 'color': C['tao'],
         'cities': ['luoyang', 'changan', 'chenliu']},
        {'key': 'hc', 'name': 'Trương Giác', 'ruler': 'Trương Giác', 'capital': 'nanpi', 'color': C['vien'],
         'cities': ['nanpi', 'ye', 'puyang', 'xuchang', 'wan']},
        {'key': 'yen', 'name': 'Lưu Yên', 'ruler': 'Lưu Yên', 'capital': 'ji', 'color': C['luu'], 'cities': ['ji']},
        {'key': 'kien', 'name': 'Tôn Kiên', 'ruler': 'Tôn Kiên', 'capital': 'xiapi', 'color': C['ton'], 'cities': ['xiapi']},
        {'key': 'dinh', 'name': 'Đinh Nguyên', 'ruler': 'Đinh Nguyên', 'capital': 'jinyang', 'cities': ['jinyang']},
        {'key': 'dong', 'name': 'Đổng Trác', 'ruler': 'Đổng Trác', 'capital': 'tianshui', 'cities': ['tianshui']},
        {'key': 'toai', 'name': 'Hàn Toại', 'ruler': 'Hàn Toại', 'capital': 'jincheng', 'cities': ['jincheng']},
        {'key': 'toan', 'name': 'Công Tôn Toản', 'ruler': 'Công Tôn Toản', 'capital': 'beiping', 'cities': ['beiping']},
        {'key': 'mao', 'name': 'Đường Mạo', 'ruler': 'Đường Mạo', 'capital': 'kuaiji', 'cities': ['kuaiji']},
    ],
    'cityMul': {'nanpi': 1.4, 'ye': 1.3, 'luoyang': 2.0, 'chenliu': 1.6, 'changan': 1.3},
    'officers': {
        'Trương Lương': ('hc', 'nanpi'), 'Trương Bảo': ('hc', 'ye'), 'Trương Yên': ('hc', 'ye'),
        'Quản Hợi': ('hc', 'puyang'), 'Bùi Nguyên Thiệu': ('hc', 'puyang'), 'Chu Thương': ('hc', 'puyang'),
        'Ba Tài': ('hc', 'xuchang'), 'Hà Nghi': ('hc', 'xuchang'), 'Lưu Tích': ('hc', 'wan'), 'Cung Đô': ('hc', 'wan'),
        'Lư Thực': ('trieu', 'luoyang'), 'Đào Khiêm': ('trieu', 'changan'), 'Vương Khuông': ('trieu', 'chenliu'),
        'Lưu Đái': ('trieu', 'chenliu'),
    },
}

# Starting relations (Nam 2026-12-16: hostile houses fight from the first turns, allies as in history).
# foe: attitude -80, player protection cut to 2 turns between them; tense -40; friend +40;
# ally: alliance for 24 months (att 60); truce: 12 months (att 20)
REL = {
    'S184': [('hc', x, 'foe') for x in ('trieu', 'yen', 'kien', 'dinh', 'dong', 'toan')] +
            [('trieu', x, 'ally') for x in ('yen', 'kien', 'dinh', 'dong', 'toan')] + [('trieu', 'toai', 'foe')],
    'S200': [('vien', 'tao', 'foe'), ('luu', 'tao', 'foe'), ('luu', 'vien', 'ally'), ('bieu', 'vien', 'friend'),
             ('ton', 'tao', 'tense'), ('ton', 'bieu', 'foe'), ('bieu', 'tien', 'foe'), ('chuong', 'lo', 'foe'),
             ('ma', 'tao', 'truce'), ('han', 'tao', 'truce'), ('cong', 'vien', 'tense')],
    'S208': [('tao', 'luu', 'foe'), ('tao', 'ton', 'foe'), ('luu', 'ton', 'ally'), ('chuong', 'lo', 'foe'),
             ('ma', 'tao', 'truce'), ('han', 'tao', 'tense'), ('huyen', 'tao', 'friend'), ('toan', 'tao', 'friend'),
             ('do', 'tao', 'friend'), ('huyen', 'luu', 'tense'), ('toan', 'luu', 'tense'), ('do', 'luu', 'tense')],
    'S219': [('tao', 'luu', 'foe'), ('ton', 'luu', 'tense'), ('ton', 'tao', 'friend')],
    'S221': [('thuc', 'ngo', 'foe'), ('thuc', 'nguy', 'foe'), ('ngo', 'nguy', 'truce')],
    'S225': [('thuc', 'man', 'foe'), ('thuc', 'ngo', 'ally'), ('thuc', 'nguy', 'foe'), ('ngo', 'nguy', 'foe')],
    'S228': [('thuc', 'nguy', 'foe'), ('ngo', 'nguy', 'foe'), ('thuc', 'ngo', 'ally'), ('cong', 'nguy', 'friend')],
}

SCEN['S189'] = {
    'name': 'Hà Tiến loạn kinh', 'start': (189, 5), 'base': 'S184',
    'desc': ('Tháng tư năm Trung Bình thứ sáu, Linh Đế băng. Đại tướng quân Hà Tiến lập cháu là Lưu Biện, nắm cả triều đình, '
             'cùng Viên Thiệu mưu diệt Thập thường thị, ngầm gọi quân các trấn về kinh: Đổng Trác từ Lương Châu, Đinh Nguyên từ '
             'Tịnh Châu. Lạc Dương như nồi nước sôi. Ai sẽ vào kinh trước, nắm lấy Thiên tử?'),
    'factions': [
        {'key': 'hatien', 'name': 'Hà Tiến', 'ruler': 'Hà Tiến', 'capital': 'luoyang', 'color': C['tao'],
         'cities': ['luoyang', 'changan', 'chenliu']},
        {'key': 'dong', 'name': 'Đổng Trác', 'ruler': 'Đổng Trác', 'capital': 'anding', 'cities': ['anding', 'tianshui']},
        {'key': 'dinh', 'name': 'Đinh Nguyên', 'ruler': 'Đinh Nguyên', 'capital': 'jinyang', 'cities': ['jinyang']},
        {'key': 'toai', 'name': 'Hàn Toại', 'ruler': 'Hàn Toại', 'capital': 'jincheng', 'color': C['han'], 'cities': ['jincheng', 'wuwei']},
        {'key': 'ngu', 'name': 'Lưu Ngu', 'ruler': 'Lưu Ngu', 'capital': 'ji', 'cities': ['ji']},
        {'key': 'toan', 'name': 'Công Tôn Toản', 'ruler': 'Công Tôn Toản', 'capital': 'beiping', 'cities': ['beiping']},
        {'key': 'cong', 'name': 'Công Tôn Độ', 'ruler': 'Công Tôn Độ', 'capital': 'xiangping', 'color': C['cong'], 'cities': ['xiangping']},
        {'key': 'yen', 'name': 'Lưu Yên', 'ruler': 'Lưu Yên', 'capital': 'chengdu', 'color': C['chuong'], 'cities': ['chengdu', 'zitong', 'jiangzhou']},
        {'key': 'kien', 'name': 'Tôn Kiên', 'ruler': 'Tôn Kiên', 'capital': 'changsha', 'color': C['ton'], 'cities': ['changsha']},
        {'key': 'khiem', 'name': 'Đào Khiêm', 'ruler': 'Đào Khiêm', 'capital': 'xiapi', 'cities': ['xiapi']},
    ],
    'cityMul': {'luoyang': 1.5, 'anding': 3.0, 'tianshui': 2.0, 'jinyang': 1.5},
    'officers': {
        # He Jin's party in the capital
        'Hà Tiến': ('hatien', 'luoyang'), 'Viên Thiệu': ('hatien', 'luoyang'), 'Viên Thuật': ('hatien', 'luoyang'),
        'Tào Tháo': ('hatien', 'luoyang'), 'Phùng Kỷ': ('hatien', 'luoyang'), 'Hứa Du': ('hatien', 'luoyang'),
        'Tuân Du': ('hatien', 'luoyang'), 'Lư Thực': ('hatien', 'luoyang'), 'Vương Doãn': ('hatien', 'luoyang'),
        'Chu Tuấn': ('hatien', 'luoyang'), 'Bào Tín': ('hatien', 'chenliu'), 'Vương Khuông': ('hatien', 'chenliu'),
        'Trương Mạc': ('hatien', 'chenliu'), 'Kiều Mạo': ('hatien', 'chenliu'), 'Hoàng Phủ Tung': ('hatien', 'changan'),
        'Thuần Vu Quỳnh': ('hatien', 'luoyang'), 'Lưu Biểu': ('hatien', 'luoyang'), 'Hàn Phức': ('hatien', 'luoyang'),
        'Lưu Đái': ('hatien', 'luoyang'), 'Khổng Trụ': ('hatien', 'luoyang'),
        # Dong Zhuo's Liang army
        'Đổng Trác': ('dong', 'anding'), 'Đổng Mân': ('dong', 'anding'), 'Lý Thôi': ('dong', 'anding'),
        'Quách Dĩ': ('dong', 'anding'), 'Ngưu Phụ': ('dong', 'anding'), 'Lý Nho': ('dong', 'anding'),
        'Phàn Trù': ('dong', 'tianshui'), 'Trương Tế': ('dong', 'tianshui'), 'Hoa Hùng': ('dong', 'anding'),
        'Từ Vinh': ('dong', 'anding'), 'Hồ Chẩn': ('dong', 'tianshui'), 'Trương Tú': ('dong', 'tianshui'),
        'Giả Hủ': ('dong', 'anding'),
        # Ding Yuan in Bing province
        'Đinh Nguyên': ('dinh', 'jinyang'), 'Lữ Bố': ('dinh', 'jinyang'), 'Trương Liêu': ('dinh', 'jinyang'),
        'Cao Thuận': ('dinh', 'jinyang'), 'Trương Dương': ('dinh', 'jinyang'), 'Hầu Thành': ('dinh', 'jinyang'),
        'Tống Hiến': ('dinh', 'jinyang'), 'Ngụy Tục': ('dinh', 'jinyang'),
        # Liang rebels: Han Sui with Ma Teng (allied since 187)
        'Hàn Toại': ('toai', 'jincheng'), 'Diêm Hành': ('toai', 'jincheng'), 'Mã Đằng': ('toai', 'wuwei'),
        'Bàng Đức': ('toai', 'wuwei'), 'Thành Công Anh': ('toai', 'jincheng'),
        'Lưu Ngu': ('ngu', 'ji'), 'Lưu Hòa': ('ngu', 'ji'), 'Điền Trù': ('ngu', 'ji'),
        'Công Tôn Toản': ('toan', 'beiping'), 'Lưu Bị': ('free', 'beiping'), 'Quan Vũ': ('free', 'beiping'),
        'Trương Phi': ('free', 'beiping'), 'Giản Ung': ('free', 'beiping'),
        'Công Tôn Độ': ('cong', 'xiangping'), 'Công Tôn Cung': ('cong', 'xiangping'), 'Công Tôn Khang': ('cong', 'xiangping'),
        'Lưu Yên': ('yen', 'chengdu'), 'Lưu Chương': ('yen', 'chengdu'), 'Ngô Ý': ('yen', 'chengdu'),
        'Ngô Ban': ('yen', 'chengdu'), 'Nghiêm Nhan': ('yen', 'jiangzhou'), 'Trương Nhậm': ('yen', 'zitong'),
        'Hoàng Quyền': ('yen', 'zitong'),
        'Tôn Kiên': ('kien', 'changsha'), 'Trình Phổ': ('kien', 'changsha'), 'Hoàng Cái': ('kien', 'changsha'),
        'Hàn Đương': ('kien', 'changsha'), 'Tổ Mậu': ('kien', 'changsha'), 'Chu Trị': ('kien', 'changsha'),
        'Tôn Bôn': ('kien', 'changsha'),
        'Đào Khiêm': ('khiem', 'xiapi'), 'Mi Trúc': ('khiem', 'xiapi'),
        'Trần Khuê': ('khiem', 'xiapi'), 'Trần Đăng': ('khiem', 'xiapi'), 'Tang Bá': ('khiem', 'xiapi'),
    },
}
REL['S189'] = [('hatien', 'dong', 'tense'), ('hatien', 'dinh', 'friend'), ('dong', 'dinh', 'foe'), ('hatien', 'toai', 'foe'),
               ('dong', 'toai', 'foe'), ('ngu', 'toan', 'tense'), ('hatien', 'kien', 'friend')]
