"""initk.py : INIT.BIN 시나리오 배너·단추·메뉴 한글화"""
import os,cv2
from kimg import *
src=open('work/ex/STILL/INIT.BIN','rb').read();D=bytearray(src)
PO=153600;IO=PO+0x800;W=608;H=232
PL,_=pal(src[PO:PO+512]);IX=np.frombuffer(src[IO:IO+W*H],'u1').reshape(H,W);A=PL[IX].astype(float);N=IX.copy()
used=np.unique(IX)
def dil(m,k=1): return cv2.dilate(m.astype('u1'),np.ones((2*k+1,2*k+1),'u1'))>0
def inp(a,m): return cv2.inpaint(a.clip(0,255).astype('u1'),m.astype('u1')*255,3,cv2.INPAINT_TELEA).astype(float)
def store(x,y,o,ok): N[y:y+o.shape[0],x:x+o.shape[1]]=near(o,PL,ok)
def ttf(t,f,s,gap=1,g=1.5):
    return bits(t,G%'14',15,gap)
B=E=G%'14'
# 1) 시나리오 배너
SC=['동탁 타도','조조의 대두','새 시대의 개막','공명의 출려','삼국의 시대']
for bx in(0,256):
    ok=np.unique(IX[0:120,bx:bx+216])
    for k,t in enumerate(SC):
        y=k*24;a=A[y:y+24,bx:bx+216];lum=a.sum(2)
        med=cv2.medianBlur(a.astype('u1'),0+9).astype(float).sum(2)
        m=np.zeros((24,216),bool);m[3:21,22:152]=1;m[3:21,194:213]=1
        tx=dil((lum>med+14)&m,2)&m
        if k==0: col=[a[(lum>np.percentile(lum[m&(lum>med+45)],70))&m].mean(0)]
        o=inp(a,tx)
        p=ttf(t,B,18,1);q=ttf('년',B,18)
        x0=25;yy=12-p.shape[0]//2
        g=place((24,216),p,x0,yy)+place((24,216),q,196,12-q.shape[0]//2)
        o=mix(o,sh(g,1,1)*.35,(20,10,10) if bx==0 else (24,16,60));o=mix(o,g.clip(0,1),col[0]);store(bx,y,o,ok)
# 2) 짙은 글자 단추
def dark(x,y,w,h,t,m=None,bg=None,gap=1,f=B,s=15,col=None,hi=.35,ok=None):
    a=A[y:y+h,x:x+w];lum=a.sum(2)
    if bg is None:
        base=cv2.medianBlur(a.astype('u1'),9).astype(float).sum(2);k=np.zeros((h,w),bool);k[2:h-2,2:w-2]=1
        tx=dil((lum<base-18)&k)&k;bg=inp(a,tx)
    if col is None: col=a[2:h-2,2:w-2][lum[2:h-2,2:w-2]<=np.percentile(lum[2:h-2,2:w-2],8)].mean(0)
    p=m if m is not None else ttf(t,f,s,gap)
    g=place((h,w),p,*center(p,0,w-2,1,h-2))
    o=mix(bg,sh(g,1,1)*hi,bg.max((0,1)));o=mix(o,g,col);store(x,y,o,np.unique(IX[y:y+h,x:x+w]) if ok is None else ok)
for y in(128,144):
    for i,t in enumerate(['시나리오','플레이어','설 정','변경 안 함']):
        dark(i*96,y,96,16,t,m=bits(t,G%'11',12,3))
def nanbg(L,th):
    S=np.stack(L).copy()
    for x in S:
        b=np.median(x.sum(2)[2:-2,2:-2]);m=x.sum(2)<b-th;m=dil(m);m[:,[0,-1]]=0;m[[0,1,-1]]=0;x[m]=np.nan
    import warnings
    with warnings.catch_warnings():
        warnings.simplefilter('ignore');r=np.nanmedian(S,0);c=np.nanmedian(r[2:-2],0);c=np.where(np.isnan(c),np.nanmedian(c,0),c)
    w=np.isnan(r);r[w]=np.broadcast_to(c,r.shape)[w];return r
# 작은 단추(호전적/이성적/보기/생략/결정)
for x in(384,416):
    ok=np.unique(IX[128:208,x:x+32]);bg=nanbg([A[128+16*i:144+16*i,x:x+32] for i in range(5)],30)
    for i,t in enumerate(['호전적','이성적','보기','생략','결정']): dark(x,128+16*i,32,16,t,m=fit(t,30,12,2),bg=bg,ok=ok)
# 군주 이름
for x in(512,544):
    ok=np.unique(IX[0:208,x:x+32]);bg=nanbg([A[16*i:16+16*i,x:x+32] for i in range(13)],60)
    for i,t in enumerate('조조 손견 유비 원소 원술 유표 동탁 유언 손책 유장 여포 손권 마등'.split()): dark(x,16*i,32,16,t,m=fit(t,30,12,3),bg=bg,ok=ok)
# 3) 메뉴
for x in(0,176):
    for i,t in enumerate(['새 게임 시작','데이터 불러오기','다른 게임 소개']):
        y=160+24*i;a=A[y:y+24,x:x+176];ok=np.unique(IX[160:232,x:x+176]);k=np.zeros((24,176),bool);k[3:21,10:168]=1
        base=cv2.medianBlur(a.astype('u1'),15).astype(float);d=np.abs(a-base).sum(2)
        o=inp(a,dil(d>45)&k)
        p=ttf(t,E,17,1,1.7);g=place((24,176),p,*center(p,0,175,2,21))
        if x==0: o=mix(mix(o,sh(g,-1,-1)*.8,(8,4,2)),g,(142,120,100))
        else: o=mix(mix(mix(o,sh(g,1,1)*.8,(255,250,236)),sh(g,-1,-1)*.25,(120,96,70)),g,(74,54,36))
        store(x,y,o,ok)
D[IO:IO+W*H]=N.tobytes()
if __name__=='__main__':
    os.makedirs('work/new/STILL',exist_ok=True);open('work/new/STILL/INIT.BIN','wb').write(D)
    im=Image.fromarray(PL[N].astype('u1'));J=Image.new('RGB',(1824,384+336))
    J.paste(im.crop((0,0,608,128)).resize((1824,384),0),(0,0));J.paste(im.crop((0,120,608,232)).resize((1824,336),0),(0,384));J.save('work/im/a.png')
