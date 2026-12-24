"""moviek.py [-p] [이름…] : 동영상 글자 한글화 → work/mov/<이름>.pkl (섹터·새 비트열). -p 간격 : 미리보기만"""
import sys,os,pickle,cv2;sys.path.insert(0,'tools')
import numpy as np
from multiprocessing import Pool
from PIL import Image,ImageDraw,ImageFont
from scipy.ndimage import gaussian_filter,binary_dilation,grey_dilation
import movsub2 as M,mdec as MD,mdecimg as MI
from movsub2 import requant,bits as nbits
import iso0,kimg
PAY=M.PAY
def L(a): return a.astype(float)@[.299,.587,.114]
def flist(n):
    J={k.split('/')[-1][:-4]:(l,s//2048) for k,l,s in iso0.Disc(iso0.src()).walk() if k.endswith('.STR')};l,k=J[n]
    with open(iso0.src(),'rb') as f: return [(c,h,b) for c,h,b in M.frame_sectors(f,l,k)]
_C={}
def once(k,f):
    if k not in _C: _C[k]=f()
    return _C[k]
def put(shape,m,x,y): return kimg.place(shape,m,x,y)
# ---- 역사 시뮬레이션 게임
def hist(img,fi):
    a=once('hist',lambda:put((240,320),(m:=kimg.bits('역사 시뮬레이션 게임',kimg.G%'14',15,2)),160-m.shape[1]//2,115))
    l=L(img);box=np.s_[108:139,60:261];dark=l[90:105,65:255].mean()
    pk=l[113:131,65:256];wh=np.percentile(pk,97)
    bgv=np.median(np.concatenate([img[100:108,60:262].reshape(-1,3),img[136:144,60:262].reshape(-1,3)]),0)
    al=np.clip((wh-bgv.mean())/(250-bgv.mean()),0,1);o=img.copy()
    if al<.02: return img
    y=np.arange(108,139);t=(y-104)/(143-104);A=img[100:108,60:261].mean(0);B=img[139:147,60:261].mean(0)
    A=gaussian_filter(A,(4,0));B=gaussian_filter(B,(4,0));f=A[None]*(1-t)[:,None,None]+B[None]*t[:,None,None]
    if dark>8: f=f+np.random.default_rng(fi).normal(0,1.2,f.shape[:2])[...,None]
    o[box]=f
    if dark>8: o=kimg.mix(o,np.clip(gaussian_filter(grey_dilation(a,size=(3,3)),.7),0,1)*.55*al,(12,12,12))
    return kimg.mix(o,a*al,(255,255,255))
# ---- 終 : 원본 유지, 아래에 작은 자막
def end(img,fi):
    lv=np.clip(np.percentile(L(img)[148:204,241:304],96)/250,0,1)*np.clip((fi-2118)/10,0,1)
    return img if lv<.02 else cap(img,'끝',214,'14',lv,272)
# ---- 타이틀 로고 : 원본 유지, 번쩍임이 끝난 뒤 작은 자막이 떠오름
def title(img,fi):
    if L(img)[40:200].mean()<8: return img
    import logok;return logok.cap(img,np.clip((fi-1130)/8,0,1))
# ---- 다른 게임 소개
def cap(img,t,y,f='14',al=1.,x=160):
    m=kimg.bits(t,kimg.G%f,{'14':15,'11':12}[f],1);g=put((240,320),m,x-m.shape[1]//2,y);o=kimg.mix(img,binary_dilation(g>0,np.ones((3,3)))*al*1.,(4,4,4));return kimg.mix(o,g*al,(250,250,250))
def musou(img,fi):
    for a,b,t in NAMES:
        if a<=fi<=b: img=cap(img,t,143 if '승리' in t else 156,'14')   # 승리 화면은 원본 글자가 y160부터
    for a,b,t in SUB:
        if a<=fi/15<b: img=cap(img,t,223,'14')
    if 1250<=fi<1287: return cap(img,'삼국무쌍',168,'14',np.clip((fi-1249)/8,0,1))
    if fi>=1287:
        o=img.copy();w=np.zeros((240,320),bool);w[193:225,72:256]=1;o[w]=np.median(img[226:232,72:256].reshape(-1,3),0)
        return cap(cap(o,"삼국무쌍 '97년 봄 발매 예정(5,800엔)",194,'11'),'많은 기대 바랍니다!!',209,'14')
    return img
NAMES=[]
SUB=[(15.9,18.2,'저 삼국지의 일기토 장면이'),(18.2,21.2,'본격 무기 격투 게임으로 새 등장!'),(24.8,27,'조조, 관우, 장비 등'),(27,29.4,'삼국지의 영웅 십여 명이'),
 (29.4,31.2,'자랑하는 무기에 목숨을 걸고'),(31.2,32.6,'최강의 기술을 갈고닦아'),(32.6,35.3,'꿈의 대결을 펼친다!'),(47.6,51,'최고의 제작진이 자신 있게 선보이는'),(51,53.3,'삼국무쌍!'),
 (73.8,75.6,'삼국무쌍을 해 보지 않고'),(75.6,78.2,'삼국지를 논하지 말라!'),(78.3,82,'1997년 봄, 드디어 발매!')]
def kong(img,fi): return cap(img,'삼국지 공명전',222,'14',np.clip((fi-1234)/8,0,1))
def san5(img,fi): return hist(img,fi) if fi<200 else cap(img,'삼국지 V',182,'14',np.clip((fi-1806)/10,0,1))
JOB={'MOVIE0':(hist,range(163,247)),'MOVIE13':(san5,[*range(72,146),*range(1807,2000)]),'MOVIE9':(end,range(2088,2240)),
 'MOVIE1':(title,range(1131,1160)),'MOVIE12':(musou,[*range(238,319),*range(358,532),*range(713,801),*range(1106,1231),*range(1250,1400)]),'MOVIE11':(kong,range(1235,1400))}
def enc(a):
    name,fi,(secs,h,bs)=a;w,H=h['w'],h['h'];mw,mh=(w+15)//16,(H+15)//16
    hd,bl=MD.decode_frame(bs,mw*mh*6);q=hd['qscale'];img=MI.decode_image(bl,w,H,q).astype(float)
    comp=np.clip(JOB[name][0](img,fi),0,255).astype(np.uint8);pad=np.zeros((mh*16,mw*16,3),np.uint8);pad[:H,:w]=comp;org=np.zeros_like(pad);org[:H,:w]=img.clip(0,255).astype(np.uint8)
    ts={}
    for mx in range(mw):
        for my in range(mh):
            s=np.s_[my*16:my*16+16,mx*16:mx*16+16]
            if np.abs(pad[s].astype(int)-org[s]).max()>3: ts[(mx*mh+my)*6]=pad[s]
    if not ts: return name,fi,None,None,q,q,comp
    B=len(secs)*PAY*8-200
    def make(q2,td,tc):
        o=[requant(x,q,q2) for x in bl]
        for i,p in ts.items(): o[i:i+6]=MI.encode_macroblock(p,q2,td,tc)
        return o
    for td,tc in((0,64),(0,36),(1,24)):
        for q2 in range(max(q,1),min(q*3+6,62)):
            o=make(q2,td,tc)
            if nbits(o)<=B: break
        else: continue
        r=MD.encode_blocks(o,q2,hd.get('version',hd.get('ver',2)))
        if len(r)<=len(secs)*PAY: return name,fi,secs,r,q,q2,comp
    return name,fi,secs,None,q,0,comp
def init(n): global NAMES;NAMES=n
if __name__=='__main__':
    A=sys.argv[1:];sp=0
    if A and A[0]=='-p': sp=int(A[1]);A=A[2:]
    # 장면이 바뀌는 프레임을 재서 정한 구간
    N=[(358,373,'주유'),(395,409,'장비'),(410,424,'전위'),(425,439,'하후돈'),(440,452,'관우'),(453,466,'조조'),(467,480,'조운'),(1147,1157,'조운 승리'),(1170,1183,'관우 승리'),(1193,1207,'조조 승리')]
    for n in A or JOB:
        F=flist(n);J=[(n,i,F[i]) for i in JOB[n][1] if i<len(F)]
        if sp: J=J[::sp]
        with Pool(10,init,(N,)) as P: R=P.map(enc,J,chunksize=2)
        print(n,len(R),'실패',[r[1] for r in R if r[2] and r[3] is None],'q 증가',max(r[5]-r[4] for r in R))
        if not sp: pickle.dump([(r[2],r[3]) for r in R if r[3]],open('work/mov/%s.pkl'%n,'wb'))
        else:
            S=Image.new('RGB',(320*5,-(-len(R)//5)*240))
            for k,r in enumerate(R): I=Image.fromarray(r[6]);ImageDraw.Draw(I).text((0,0),str(r[1]),(255,255,0));S.paste(I,(k%5*320,k//5*240))
            S.save('work/im/mv_%s.png'%n)
