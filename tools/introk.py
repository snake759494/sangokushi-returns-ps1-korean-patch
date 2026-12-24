"""introk.py : INTRDCTN.BIN '다른 게임 소개' 로고 3개(80×80, 팔레트 512 + 그림 6400, 0x25800부터) — 원본 로고 유지, 아래 빈 곳에 작은 자막"""
from kimg import *
from scipy.ndimage import binary_dilation
src=open('work/ex/STILL/INTRDCTN.BIN','rb').read();D=bytearray(src);V=[]
for k,(t,y) in enumerate((('삼국지 공명전',66),('삼국무쌍',62),('삼국지 V',62))):
    o=153600+6912*k;P=pal(src[o:])[0];A=np.frombuffer(src[o+512:o+6912],'u1').reshape(80,80)
    m=bits(t,G%'9',10,1);g=place((80,80),m,40-m.shape[1]//2,y)>0;e=binary_dilation(g,np.ones((3,3)))&~g
    ok=np.unique(A);lum=P[ok]@np.array([.3,.59,.11])-(P[ok].max(1)-P[ok].min(1))*.5;w=ok[lum.argmax()];b=ok[P[ok].sum(1).argmin()]
    N=A.copy();N[e]=b;N[g]=w;print(t,m.shape,'글자색',P[w],'바탕',P[b]);D[o+512:o+6912]=N.tobytes();V.append((P[A],P[N]))
open('work/new/STILL/INTRDCTN.BIN','wb').write(D)
J=np.concatenate([np.concatenate(v,0) for v in V],1);Image.fromarray(np.uint8(J)).resize((1440,960),0).save('work/im/e.png')
