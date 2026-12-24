"""logok.py : 타이틀(OPEN.BIN) — 원본 로고는 그대로 두고 위쪽 빈 하늘에 작은 자막 '삼국지 리턴즈'
원본 잉크: 로고 y26~181 x13~304, PRESS START y188~202 → 자막 잉크 y12~22(테두리 11~23), 로고 가운데에 맞춤"""
from kimg import *
from scipy.ndimage import binary_dilation
def cap(img,al=1.):
    """240×320×3 그림에 자막. 동영상(MOVIE1)과 정지 화면이 같은 함수를 씀"""
    m=bits('삼국지 리턴즈',G%'11',12,1);g=place((240,320),m,round(158.5-(m.shape[1]-1)/2),12)
    return mix(mix(img,binary_dilation(g>0,np.ones((3,3)))*al,(4,4,4)),g*al,(250,250,250))
if __name__=='__main__':
    import os
    src=open('work/ex/STILL/OPEN.BIN','rb').read();u=np.frombuffer(src[:153600],'<u2').reshape(240,320).astype(int)
    O=np.stack([u&31,u>>5&31,u>>10&31],-1)*255/31.;o=cap(O);ch=np.abs(o-O).max(2)>1
    v=np.rint(o.clip(0,255)*31/255).astype(int);n=np.where(ch,v[...,0]|v[...,1]<<5|v[...,2]<<10|(u&0x8000),u)
    y,x=np.where(ch);print('바뀐 칸 y',y.min(),y.max(),'x',x.min(),x.max());assert y.max()<26
    open('work/new/STILL/OPEN.BIN','wb').write(n.astype('<u2').tobytes()+src[153600:])
