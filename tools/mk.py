# t2(2인) 상태와 이름을 세 글자로 늘린 t3 만들기
import subprocess,sys,os;sys.path.insert(0,'tools')
c='run:1500 start:200 run:900 start:200 a:200 save:title start:300 a:200 a:150 a:120 right:30 right:30 a:120 a:120 right:30 a:120 y:60 y:60 y:60 y:60 y:60 a:120 y:60 y:60 y:60 y:60 y:60 a:120 a:150 down:15 down:15 down:15 a:150 a:150 a:200 a:300 run:200 save:t2 ram:t2'
subprocess.run([sys.executable,'tools/s.py','46840']+c.split(),stdout=subprocess.DEVNULL)
from emu import Emu
e=Emu(46840);A=0x73c0c+0x8000f800;r=bytearray(e.read(A,20*256));k=None
for i in range(256):
    n=bytes(r[20*i:20*i+8]).split(b'\0')[0]
    if len(n)==6 and k is None: k=n[4:6]
for i in range(256):
    n=bytes(r[20*i:20*i+8]).split(b'\0')[0]
    if len(n)==4: r[20*i+4:20*i+6]=k;r[20*i+6]=0
for o in range(0,len(r),1000): e(cmd='write',addr='%x'%(A+o),hex=bytes(r[o:o+1000]).hex())
e(cmd='save',path=os.path.abspath('work/s/t3.st'));e.run(2)
