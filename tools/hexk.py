"""hexk.py : HEX.BIN 전투 화면 '攻撃側/守備側' → '공격측/수비측'"""
from kimg import *
src=open('work/ex/STILL/HEX.BIN','rb').read();D=bytearray(src);P=pal(open('work/ex/STILL/BG.BIN','rb').read())[0]
A=np.frombuffer(src[512:512+64*250],'u1').reshape(250,64);L=P[A].astype(float)
for y0,t in((149,'공격측'),(197,'수비측')):
    R=L[y0:y0+48]
    # 글자 상자: 밝은 획
    X0,X1,Y0,Y1=15,50,3,14      # 원본을 3배 확대해 잰 글자 상자
    print(t,'원본 상자 x%d~%d y%d~%d'%(X0,X1,Y0,Y1))
    # 바탕: 글자 칸은 좌우 바깥(10~12, 53~55열) 사이를 부드럽게 이음 + 잔무늬
    o=R.copy();l=R[2:17,8:12].mean(1);r=R[2:17,53:57].mean(1);w=np.linspace(0,1,44)[None,:,None];rng=np.random.RandomState(1)
    n=R[20:35,10:54];n=n-n.mean((0,1))-(n.mean(0,keepdims=True)-n.mean((0,1)))
    o[2:17,10:54]=l[:,None]*(1-w)+r[:,None]*w+n*.8
    k=fit(t,X1-X0+1,Y1-Y0+1,2);a=place((48,64),k,round((X0+X1+1-k.shape[1])/2),round((Y0+Y1+1-k.shape[0])/2))
    e=np.zeros_like(a)
    for dx in(-1,0,1):
        for dy in(-1,0,1): e=np.maximum(e,sh(a,dx,dy))
    o=mix(mix(o,e*.75,(24,22,18)),a,(190,168,132))
    N=A[y0:y0+48].copy();q=near(o,P,np.unique(A[y0:y0+48]));N[2:17,9:55]=q[2:17,9:55]
    s=512+64*y0;D[s:s+64*48]=N.tobytes()
open('work/new/STILL/HEX.BIN','wb').write(D)
S=np.concatenate([P[A[149:245]],P[np.frombuffer(bytes(D[512:512+64*250]),'u1').reshape(250,64)[149:245]]],1);Image.fromarray(np.uint8(S)).resize((768,576),0).save('work/im/e.png')
