import cv2, numpy as np
from PIL import Image
def load(p,box): return np.asarray(Image.open(p).convert('RGB').crop(box)).copy()
A='/mnt/user-data/uploads/05a4c177-IMG_7326.png'; Bp='/mnt/user-data/uploads/b13ff8fa-IMG_7328.png'
jobs={'k_congtrinh':(A,(25,962,1265,1345),[(160,95,195,120),(490,95,545,140),(95,205,175,240)]),
      'k_timkiem':(A,(25,1410,1265,1795),[(160,530,210,615)]),
      'k_trian':(Bp,(5,1185,1285,1600),[(240,95,315,180),(505,90,565,150),(715,200,745,240),(435,180,490,250)])}
for k,(p,box,gl) in jobs.items():
    a=load(p,box); x0,y0=box[0],box[1]
    # banner-crop coords of glyph boxes are relative to ban1/ban2 crops: ban1 starts y=940, ban2 y=1170
    oy = 940 if p==A else 1170
    mask=np.zeros(a.shape[:2],np.uint8)
    for (gx0,gy0,gx1,gy1) in gl:
        X0,Y0,X1,Y1=gx0-x0,gy0+oy-y0,gx1-x0,gy1+oy-y0
        sub=a[Y0:Y1,X0:X1].astype(int); lum=sub.mean(2); med=np.median(lum)
        m=(np.abs(lum-med)>28).astype(np.uint8)*255
        m=cv2.dilate(m,np.ones((3,3),np.uint8),2)
        mask[Y0:Y1,X0:X1]=np.maximum(mask[Y0:Y1,X0:X1],m)
    out=cv2.inpaint(a,mask,5,cv2.INPAINT_TELEA)
    # transparent outside frame: flood from border on near-bg pixels
    bg=out[2,2].astype(int); d=np.abs(out.astype(int)-bg).sum(2)<60
    ff=np.zeros((a.shape[0]+2,a.shape[1]+2),np.uint8); reg=(~d).astype(np.uint8)
    alpha=np.full(a.shape[:2],255,np.uint8)
    from scipy import ndimage
    lab,n=ndimage.label(d); edge=set(lab[0,:])|set(lab[-1,:])|set(lab[:,0])|set(lab[:,-1]); edge.discard(0)
    alpha[np.isin(lab,list(edge))]=0
    im=Image.fromarray(np.dstack([out,alpha]))
    H=98; W=round(im.width*H/im.height)
    im=im.resize((W,H),Image.LANCZOS); im.save(f'{k}.webp',quality=88); print(k,im.size)
    Image.fromarray(out).save(f'{k}_full.png')
