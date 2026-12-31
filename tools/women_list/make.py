# Women list workbook from index.html: python3 tools/women_list/make.py index.html out.xlsx ver
import json,re,sys
from openpyxl import Workbook
from openpyxl.styles import Font,PatternFill,Alignment,Border,Side
from openpyxl.utils import get_column_letter
src,out,ver=sys.argv[1:4]
s=open(src,encoding='utf8').read()
i=s.index('window.__TQ_DATA__=')+19;D,_=json.JSONDecoder().raw_decode(s[i:])
O=D['officers']; BY={o['id']:o for o in O['officers']}
V=json.loads(re.search(r'const ART_VAR = (\{.*?\});',s).group(1))
G=json.loads(re.search(r'const GIFTS = (\{.*?\});',s).group(1))
SKN=dict(re.findall(r'"([a-z_0-9]+)":\{(?:"[a-z]+":(?:"[^"]*"|[0-9.]+),)*?"name":"([^"]+)"',s))
W=sorted([o for o in O['officers'] if o.get('f')],key=lambda o:o['n'])
OWN={'child':'con','father':'cha','mother':'mẹ','sibling':'anh chị em','kin':'họ hàng','sworn_brother':'kết nghĩa'}
REV={'child':'cha/mẹ','father':'con','mother':'con','sibling':'anh chị em','sworn_brother':'kết nghĩa'}
def husbands(oid):
    r=[]
    for a,b,*_ in O['marriages']:
        if b==oid and a in BY: r.append(BY[a]['n'])
        elif a==oid and b in BY: r.append(BY[b]['n'])
    return ', '.join(dict.fromkeys(r))
def kin(o):
    out=[f"{BY[r[1]]['n']} ({OWN.get(r[0],r[0])})" for r in o.get('r',[]) if r[1] in BY]
    for x in O['officers']:
        for r in x.get('r',[]):
            if r[1]==o['id'] and r[0] in REV: out.append(f"{x['n']} ({REV[r[0]]})")
    return ', '.join(dict.fromkeys(out))
def yr(v): return None if v in (None,0,999,9999) else v
wb=Workbook(); ws=wb.active; ws.title='Nữ tướng'
H=['STT','Mã','Tên','Chữ Hán','Năm sinh','Năm mất','Ra mắt','Chồng','Họ hàng','Thống','Võ','Trí','Chính','Mị','Tổng 5 chỉ số','Kỹ năng','Quà riêng','Tác dụng quà','Số chân dung','Số chiến đấu','Tổng số ảnh','Tiểu sử']
ws.append(H)
for n,o in enumerate(W,1):
    r=n+1; p,b=V.get(o['id'],[1,1]); g=G.get(o['id'],['',''])
    ws.append([n,o['id'],o['n'],o.get('zh'),yr(o.get('b')),yr(o.get('d')),yr(o.get('de')),husbands(o['id']),kin(o),*o['s'],f'=SUM(J{r}:N{r})',', '.join(SKN.get(k,k) for k in (o.get('ks') or [o.get('k')]) if k),g[0],g[1],p,b,f'=S{r}+T{r}',o.get('bio','')])
last=len(W)+1
F=Font(name='Arial',size=10); HF=Font(name='Arial',size=10,bold=True,color='FFFFFF'); fill=PatternFill('solid',fgColor='8B1A1A'); thin=Side(style='thin',color='C8B88A')
for row in ws.iter_rows(min_row=1,max_row=last):
    for c in row:
        c.font=F; c.border=Border(top=thin,bottom=thin,left=thin,right=thin); c.alignment=Alignment(vertical='top',wrap_text=c.column in (8,9,16,17,18,22))
for c in ws[1]: c.font=HF; c.fill=fill; c.alignment=Alignment(horizontal='center',vertical='center',wrap_text=True)
for k,w in enumerate([5,8,20,10,8,8,8,22,30,6,6,6,6,6,8,22,22,34,8,8,8,70],1): ws.column_dimensions[get_column_letter(k)].width=w
ws.freeze_panes='D2'; ws.auto_filter.ref=f'A1:{get_column_letter(len(H))}{last}'
t=wb.create_sheet('Tổng hợp',0); N="'Nữ tướng'!"
t.append([f'Danh sách nữ tướng, game bản v{ver}','']); t.append(['',''])
for a,b in [('Số nữ tướng',f"=COUNTA({N}C2:C{last})"),('Tổng số ảnh chân dung',f"=SUM({N}S2:S{last})"),('Tổng số ảnh chiến đấu',f"=SUM({N}T2:T{last})"),
 ('Số nàng chỉ có 1 chân dung',f"=COUNTIF({N}S2:S{last},1)"),('Số nàng chỉ có 1 ảnh chiến đấu',f"=COUNTIF({N}T2:T{last},1)"),
 ('Người nhiều ảnh nhất',f"=INDEX({N}C2:C{last},MATCH(MAX({N}U2:U{last}),{N}U2:U{last},0))"),
 ('Võ cao nhất',f"=MAX({N}K2:K{last})"),('Trí cao nhất',f"=MAX({N}L2:L{last})"),('Mị cao nhất',f"=MAX({N}N2:N{last})")]: t.append([a,b])
t.append(['','']); t.append([f'Số liệu lấy từ dữ liệu game v{ver}. Năm để trống là không rõ. Số ảnh là số ảnh đang có trong game, khớp folder image\\Nữ. Sắp xếp theo tên; bấm mũi tên ở hàng tiêu đề sheet "Nữ tướng" để lọc.',''])
for row in t.iter_rows():
    for c in row: c.font=F
t['A1'].font=Font(name='Arial',size=13,bold=True,color='8B1A1A'); t.column_dimensions['A'].width=38; t.column_dimensions['B'].width=22
u=wb.create_sheet('Cần bổ sung ảnh'); u.append(['Tên','Số chân dung','Số chiến đấu','Cần thêm'])
for o in W:
    p_,b_=V.get(o['id'],[1,1])
    if p_<=2 or b_<=2: u.append([o['n'],p_,b_,', '.join(x for x,c in (('chân dung',p_),('chiến đấu',b_)) if c<=2)])
for row in u.iter_rows():
    for c in row: c.font=F; c.border=Border(top=thin,bottom=thin,left=thin,right=thin)
for c in u[1]: c.font=HF; c.fill=fill
for k,w in enumerate([22,12,12,24],1): u.column_dimensions[get_column_letter(k)].width=w
u.freeze_panes='A2'
wb.save(out); print(len(W),'women; no gift:',[o['n'] for o in W if o['id'] not in G])
