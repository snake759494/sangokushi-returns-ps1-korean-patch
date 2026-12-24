"""chk.py : 원본↔한글판 비교. 바뀐 섹터 수, 바뀐 섹터의 EDC/ECC 재계산 일치, work/new 파일이 디스크에 들어갔는지"""
import sys,os,glob;sys.path.insert(0,'tools')
import numpy as np,iso0,isow
S=iso0.src();K=S.replace('Japan','Korean')
assert os.path.getsize(S)==os.path.getsize(K);N=os.path.getsize(S)//2352
a=np.memmap(S,np.uint8,'r').reshape(N,2352);b=np.memmap(K,np.uint8,'r').reshape(N,2352)
ch=np.concatenate([i+np.where((a[i:i+4096]!=b[i:i+4096]).any(1))[0] for i in range(0,N,4096)])
print('섹터',N,'바뀜',len(ch));bad=0
from concurrent.futures import ThreadPoolExecutor
def one(i):
    x=np.array(b[ch[i:i+512]]);y=np.array(a[ch[i:i+512]]);assert (x[:,:20]==y[:,:20]).all()
    return int((isow.fix(x.copy())!=x).any(1).sum())
with ThreadPoolExecutor(6) as t: bad=sum(t.map(one,range(0,len(ch),512)))
print('EDC/ECC 불일치',bad)
W={n.split(';')[0]:(l,z) for n,l,z in iso0.Disc(S).walk()}
from collections import Counter
C=Counter()
for c in ch:
    C[next((n for n,(l,z) in W.items() if l<=c<l+max(1,-(-z//2048))),'?')]+=1
print(C)
for r,d,fs in os.walk('work/new'):
    for n in fs:
        l,z=next(v for k,v in W.items() if k.endswith(n));q=b[l:l+-(-z//2048),24:2072].tobytes()[:z];print(n,q==open(os.path.join(r,n),'rb').read())
