"""disk.py [-n] : 한글판 Track 1 갱신. -n 새로 복사. work/new 의 파일을 원본 디렉터리 위치에 씀(같은 크기 이하)"""
import sys,os,shutil,glob;sys.path.insert(0,'tools')
import iso0,isow
S=iso0.src();K=S.replace('Japan','Korean')
if '-n' in sys.argv or not os.path.exists(K):
    shutil.copyfile(S,K);shutil.copyfile(S.replace('Track 1','Track 2'),K.replace('Track 1','Track 2'))
    c=open(S.replace(' (Track 1).bin','.cue')).read().replace('Japan','Korean');open(K.replace(' (Track 1).bin','.cue'),'w',newline='\r\n').write(c)
W={n.split(';')[0]:(l,z) for n,l,z in iso0.Disc(S).walk()}
with open(K,'r+b') as f:
    for r,d,fs in os.walk('work/new'):
        for n in fs:
            p=os.path.join(r,n);k=os.path.relpath(p,'work/new').replace('\\','/')
            m=[x for x in W if x==k or x.endswith('/'+k)]
            assert len(m)==1,(k,m);l,z=W[m[0]];b=open(p,'rb').read();assert len(b)==z,(k,len(b),z)
            isow.write(f,l,b);print(k,l,z)

    if '-m' in sys.argv or '-n' in sys.argv:      # 동영상(work/mov/*.pkl)
        import pickle,struct,numpy as np
        PAY=2016
        for p in glob.glob('work/mov/MOVIE*.pkl'):
            l0,z=W['MOVIE/%s.STR'%os.path.basename(p)[:-4]];A=[];L=[]
            for secs,nb in pickle.load(open(p,'rb')):
                for k,r in enumerate(secs):
                    l=l0+r;f.seek(l*2352);n=bytearray(f.read(2352));assert n[24:28]==bytes([0x60,1,1,0x80])
                    c=nb[k*PAY:k*PAY+PAY];n[56:56+PAY]=c+bytes(PAY-len(c));struct.pack_into('<I',n,36,len(nb)+3&~3);n[44:52]=nb[:8]
                    A.append(np.frombuffer(bytes(n),np.uint8));L.append(l)
            A=np.stack(A)
            for i in range(0,len(A),2048):
                for l,x in zip(L[i:i+2048],isow.fix(A[i:i+2048].copy())): f.seek(l*2352);f.write(x.tobytes())
            print(p,len(A))
