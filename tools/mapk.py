"""mapk.py : MAIN_MAP.BIN 주 이름, BG.BIN 금색 글자 한글화"""
import os,cv2
from kimg import *
from scipy.ndimage import label,binary_dilation
src=open('work/ex/STILL/MAIN_MAP.BIN','rb').read();D=bytearray(src)
PL,_=pal(src[0x12200:]);IX=np.frombuffer(src[0x12400:0x12400+192*192],'u1').reshape(192,192);A=PL[IX].astype(float)
# 원본 글자 중심(8배 확대해 잰 값)에서 흰 획+검은 테두리 화소만 골라 잉크 상자를 잰다
NM=dict(유주=(152,20),대주=(86,25),병주=(106,38),기주=(138,36),청주=(165,41),량주=(35,37),연주=(137,56),서주=(172,59),옹주=(67,62),사례=(104,60),예주=(127,74),익주=(43,107),양주=(157,102),형주=(95,117),교주=(56,156))
W_=A.min(2)>185;K_=A.max(2)<70;ink=W_&binary_dilation(K_,np.ones((3,3)))
o=A.copy();BX={};M_=np.zeros((192,192),bool)
for t,(x,y) in NM.items():
    s_=np.s_[y-7:y+8,x-12:x+13];c=ink[s_];ys=np.where(c.sum(1)>=2)[0];xs=np.where(c.sum(0)>=2)[0]
    BX[t]=b=(x-12+xs[0],x-12+xs[-1],y-7+ys[0],y-7+ys[-1]);X0,X1,Y0,Y1=b
    m=np.zeros((192,192),bool);m[Y0-2:Y1+3,X0-2:X1+3]=1;M_|=m
    print(t,'x%d~%d y%d~%d %dx%d'%(X0,X1,Y0,Y1,X1-X0+1,Y1-Y0+1))
o=cv2.inpaint(A.astype('u1'),M_.astype('u1')*255,3,cv2.INPAINT_TELEA).astype(float)
rng=np.random.default_rng(2);o[M_]+=(rng.normal(0,7,(192,192,1)))[M_]
ok=np.unique(IX)
for t,(X0,X1,Y0,Y1) in BX.items():
    m=bits(t,G%'9',10,1);X=X0+int(round((X1-X0+1-m.shape[1])/2));Y=Y0+int(round((Y1-Y0+1-m.shape[0])/2))
    g=place((192,192),m,X,Y);o=mix(mix(o,binary_dilation(g>0,np.ones((3,3)))*1.,(20,20,20)),g,(240,240,240))
o=o.clip(0,255)
N=near(o,PL,ok)
same=np.abs(o-A).max(2)<1;N[same]=IX[same]
D[0x12400:0x12400+192*192]=N.tobytes()
# 금색 三國志
s2=open('work/ex/STILL/BG.BIN','rb').read();E2=bytearray(s2);P2,_=pal(s2[0x4a00:]);I2=np.frombuffer(s2[0x4c00:0x4c00+96*192],'u1').reshape(192,96)
T=I2[:30];n=T.copy();bgv=np.bincount(T.ravel()).argmax();n[:]=bgv
C=P2[T].astype(float);on=T!=bgv
sz=[]
lb=on.any(0);xs=np.where(lb)[0];gr=np.split(xs,np.where(np.diff(xs)>4)[0]+1);print([(g[0],g[-1],np.where(on[:,g[0]:g[-1]+1].any(1))[0][[0,-1]]) for g in gr],bgv,P2[bgv])
o2=np.zeros((30,96,3));al=np.zeros((30,96))
grad=np.array([C[y][on[y]].mean(0) if on[y].sum()>2 else [np.nan]*3 for y in range(30)])
gi=np.where(~np.isnan(grad[:,0]))[0];grad=np.stack([np.interp(np.arange(30),gi,grad[gi,c]) for c in range(3)],1)
rng=np.random.default_rng(1)
m=bits('삼국지',G%'14',15,7);cx=(gr[0][0]+gr[-1][-1]+1)/2;al=place((30,96),m,int(round(cx-m.shape[1]/2)),16-m.shape[0]//2)
col=grad[:,None]*(.8+.45*rng.random((30,96,1)))
hi=al>.5;ed=hi&~sh(hi*1.,1,1).astype(bool);col=np.where(ed[...,None],col*1.25,col)
ok2=np.unique(T[on]);q=near(col.clip(0,255),P2,ok2);n[hi]=q[hi]
R=E2;b=I2.copy();b[:30]=n;R[0x4c00:0x4c00+96*192]=b.tobytes()
if __name__=='__main__':
    open('work/new/STILL/MAIN_MAP.BIN','wb').write(D);open('work/new/STILL/BG.BIN','wb').write(E2)
    J=Image.new('RGB',(1160,768));J.paste(Image.fromarray(PL[N].astype('u1')).resize((768,768),0),(0,0));J.paste(Image.fromarray(P2[b].astype('u1')).crop((0,0,96,192)).resize((384,768),0),(776,0));J.save('work/im/b.png')
