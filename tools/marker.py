"""marker.py : MARKER.BIN(명령 탭·이름표·설정 단추) 한글화"""
import os
from kimg import *
CMD='''인사 등용 수색 포상 현역 침공 재야 방랑 군사 전쟁 징병 훈련 재편 제조 축성 내정 수송 개발 홍수 구휼 금찾기 철찾기 징수 약탈
외교 금차용 금상환 쌀차용 쌀상환 토지 교환 요구 혼인 선물 공동 정전 상인 쌀판매 쌀구매 정보 각국 영지 무장 국내 수하 주별 대기 기타
조언 위임 해임 밀계 백성 쌀방화 옥새 방랑 기능 저장 읽기 관전 이탈 종료 전쟁 마우스 애니 음향 속도 거병 은둔 승낙 거절 참수
설득 이동 일반 욕설 산개 집결 공격 일제 돌격 계략 화계 도주 퇴각 항복 보고 방면 몰살 금 쌀 서적 명마 방문 편지 국력
타국 종료 설정 처음 금1만 딸혼인'''.split()
P24='성 토지 홍수 인구 민심 무장 재야 병사 명마 철 금 쌀 빚 금리 시세 군주 태수 적대 공헌 충성 나이 신체 지력 무력 매력 운세 경험 사기 훈련 장비 수군 적대 공헌 딸 옥새 병사'.split()
OTH=[(0x1ce00,32,'신분'),(0x1d000,32,'지위'),(0x1d200,48,'무장'),(0x1d500,48,'병사')]+[(0x1d800+0x180*i,24,t) for i,t in enumerate('국 무장 재야 명마 토지 홍수 민심'.split())]+[(0x1e280+0x100*i,16,t) for i,t in enumerate('위전성')]+[(0x1e580+0x280*i,40,t) for i,t in enumerate('금쌀철')]+[(0x1ed00,48,'태수'),(0x1f000,56,'인구'),(0x1f380,48,'군주'),(0x1f680,24,'기동')]
assert len(CMD)==102 and len(P24)==36,(len(CMD),len(P24))
src=open('work/ex/STILL/MARKER.BIN','rb').read();D=bytearray(src)
PL,raw=pal(open('work/ex/STILL/BG.BIN','rb').read());ALL=np.arange(256)
def get(o,w): return np.frombuffer(src[o:o+w*16],'u1').reshape(16,w)
used=np.unique(np.frombuffer(src[:0x1fd00],'u1'))
def med(L): return np.median(np.stack([PL[a] for a in L]),0)
def mmed(L,th):
    """글자(어두운 곳)와 그 둘레를 뺀 중앙값"""
    A=np.stack([PL[a].astype(float) for a in L])
    for x in A:
        m=x.sum(2)<th;m=m|sh(m*1.,1,0).astype(bool)|sh(m*1.,-1,0).astype(bool)|sh(m*1.,0,1).astype(bool)|sh(m*1.,1,1).astype(bool)
        m[:,[0,-1]]=0;m[[0,1,14,15]]=0;x[m]=np.nan
    r=np.nanmedian(A,0);y=np.nanmedian(r[2:14],0);w=np.isnan(r);r[w]=np.broadcast_to(y,r.shape)[w];return r
def put(o,rgb,keep=None):
    D[o:o+rgb.shape[0]*rgb.shape[1]]=near(rgb,PL,used).tobytes()
for st in(0,1):
    B=med([get((st*102+k)*512,32) for k in range(102)])
    for k,t in enumerate(CMD):
        m=fit(t,29,12);a=place((16,32),m,*center(m,0,29,1,13));S=sh(a,1,1)
        o=mix(mix(B,S*.9,(16,12,16)),a,(255,255,255) if st else (206,190,156))
        o[15]=B[15];o[:,30:]=B[:,30:];put((st*102+k)*512,o)
def plate24(t):
    """원본 잉크가 22×11이라 갈무리11로 통일"""
    m=bits(t,G%'11',12);return m if m.shape[1]<=22 else bits(t,G%'11',12,1,True)
def plate(B,w,t):
    if t=='무장' and w>40: gap=4
    m=plate24(t) if w==24 else fit(t,w-2,12,2 if w<30 else 4);a=place((16,w),m,*center(m,1 if w==24 else 0,w-2,1,14))
    o=mix(B,sh(a,1,1)*.45,(222,206,156));return mix(o,a,(24,20,16))
B24=[mmed([get(0x19800+0x180*k,24) for k in range(16)],290),mmed([get(0x19800+0x180*k,24) for k in range(16,36)]+[get(0x1d800+0x180*k,24) for k in range(7)],290)]
for b in B24: b[2:14,21:23]=b[2:14,17:19]
for k,t in enumerate(P24): put(0x19800+0x180*k,plate(B24[k>=16],24,t))
def clean(o,w):
    """넓은 이름표: 글자 없는 왼쪽·오른쪽 여백으로 가운데를 채움"""
    a=PL[get(o,w)].astype(float);lum=a.sum(2);e=(lum[2:14]<230).any(0);x=np.where(e[3:-3])[0]+3
    if w in(16,24): return None
    l,r=x[0]-1,x[-1]+2;b=a.copy();n=min(l-3,w-3-r)
    L=a[:,3:l];R=a[:,r:w-3]
    fill=np.concatenate([L[:,::-1],R[:,::-1]],1);k=r-l
    while fill.shape[1]<k: fill=np.concatenate([fill,fill[:,::-1]],1)
    b[:,l:r]=fill[:,:k];return b
for o,w,t in OTH:
    b=clean(o,w)
    if w==24: b=B24[1] if o!=0x1f680 else B24[1]
    if w==16: b=np.concatenate([B24[1][:,:8],B24[1][:,16:]],1)
    put(o,plate(b,w,t))
# 설정 단추 32×16 : 見る 見ない ステレオ モノラル ON OFF ×2
S0=0x20340
SET=['보기','생략','스테레오','모노']
def setb(k): return np.frombuffer(src[S0+k*512:S0+k*512+512],'u1').reshape(16,32)
for st in(0,1):
    L=[setb(st*6+k) for k in range(6)];B=np.percentile(np.stack([PL[x] for x in L]),75,axis=0)
    for k,t in enumerate(SET):
        m=fit(t,31,12,2);a=place((16,32),m,*center(m,0,31,1,14))
        o=mix(mix(B,sh(a,1,1)*.3,(230,236,255) if st else (140,150,190)),a,(12,12,28));put(S0+(st*6+k)*512,o)
for k,t in((5,'금'),(6,'쌀')):
    o=0x21b40+k*256;b=PL[get(o,16)].astype(float);l=b.sum(2)
    c=np.median(b[3:13,3:13][l[3:13,3:13]>np.median(l[3:13,3:13])],0);b[2:13,2:13]=c*.92
    m=bits(t,G%'11',12);a=place((16,16),m,*center(m,1,13,1,13));put(o,mix(mix(b,sh(a,1,1)*.35,(240,236,220)),a,(20,16,16)))
if __name__=='__main__':
    assert len(D)==len(src);os.makedirs('work/new/STILL',exist_ok=True);open('work/new/STILL/MARKER.BIN','wb').write(D)
    from raw import view
    bg=open('work/ex/STILL/BG.BIN','rb').read()[:512]
    I=Image.new('RGB',(1230,1000));x=y=0
    for o,w in [(k*512,32) for k in range(102)]+[(k*512,32) for k in range(102,204,7)]+[(0x19800+0x180*k,24) for k in range(36)]+[(o,w) for o,w,t in OTH]+[(S0+k*512,32) for k in range(12)]+[(0x21b40+k*256,16) for k in range(10)]:
        if x+w*3>1230: x=0;y+=52
        for q,z in((D,0),):
            I.paste(Image.fromarray(view(bytes(q[o:o+w*16])+bg,8,w,0,16,w*16)).resize((w*3,48),0),(x,y+z))
        x+=w*3+4
    I.save('work/im/m.png')
