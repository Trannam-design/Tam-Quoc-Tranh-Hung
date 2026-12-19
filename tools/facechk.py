import onnxruntime as ort, numpy as np, os, json
from PIL import Image
ort.set_default_logger_severity(3)
sess=ort.InferenceSession('/tmp/fd/rfb320.onnx'); inp=sess.get_inputs()[0].name
def face(path):
    im=Image.open(path).convert('RGB').resize((240,240)); can=Image.new('RGB',(320,240)); can.paste(im,(0,0))
    a=(np.asarray(can).astype(np.float32)-127)/128
    s,b=sess.run(None,{inp:a.transpose(2,0,1)[None]}); p=s[0,:,1]; i=p.argmax()
    if p[i]<.5: return None
    return [round(float(x),2) for x in [p[i],*(b[0,i]*np.array([320,240,320,240])/240)]]
def bad(f):
    if not f: return 'noface'
    p,x1,y1,x2,y2=f; cx=(x1+x2)/2; cy=(y1+y2)/2; w=x2-x1
    if w<.26: return 'small'
    if not .28<cx<.72: return 'offx'
    if not .2<cy<.68: return 'offy'
    if x1<-.06 or x2>1.06: return 'cut'
    return ''
r={}
for f in sorted(os.listdir('ic')):
    k=f[:-5]; cur=('fix/' if os.path.exists('fix/'+f) else 'ic/')+f
    fc=face(cur); fn=face('new/'+f) if os.path.exists('new/'+f) else None
    r[k]=dict(cur=bad(fc),fc=fc,new=bad(fn) if fn or os.path.exists('new/'+f) else 'none',fn=fn)
json.dump(r,open('facechk.json','w'))
b=[k for k,v in r.items() if v['cur']]
print(len(b)); print([(k,r[k]['cur'],r[k]['new']) for k in b])
