# 조언 창에 원하는 문장을 이름과 함께 강제로 띄움 : adv.py 오프셋…
import sys,struct,subprocess;sys.path[:0]=['tools','work']
import txt
O,R=txt.rows();N=open('work/new/SLPS_004.74','rb').read();B=0x8000f800
def new(o):
    r=[x for x in R[o] if x[0]=='i'][0];a=struct.unpack_from('<I',N,r[1])[0];l=struct.unpack_from('<I',N,r[2])[0]
    return (((l&0xffff)<<16)+(((a&0xffff)^0x8000)-0x8000))&0xffffffff
def la(r,v): return [0x3c000000|r<<16|((v+0x8000)>>16),0x24000000|r<<21|r<<16|(v&0xffff)]
NM=0x73c0c+B;S=[]
arg=[x for x in sys.argv[1:] if ':' not in x and '*' not in x];EX=[x for x in sys.argv[1:] if x not in arg]
for o in arg:
    v=new(int(o,16))
    c=[0x2404ffff]+la(5,v)+la(6,NM+20*10)+la(7,NM+20*11)+[0x0c000000|(0x8001ea14&0xfffffff)>>2,0,0x08000000|(0x800207e0&0xfffffff)>>2,0]
    c0=[0]*((0x8002071c-0x800206e8)//4)           # 군사 유무 검사 건너뜀
    b=struct.pack('<%dI'%(len(c0)+len(c)),*c0,*c).hex()
    S+=['load:t3','w:800206e8:'+b,'-right:15*5','-a:60','-a:5','run:60','run:90']
S+=sys.argv and EX
subprocess.run([sys.executable,'tools/par.py','d']+S)
