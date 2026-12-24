import sys,struct,subprocess,re,io,contextlib;sys.path[:0]=['tools','work']
import txt
O,R=txt.rows()
with contextlib.redirect_stdout(io.StringIO()): 
    sys.argv=['x'];src=open('tools/build.py',encoding='utf8').read().split('# ---- 문자열 배치')[0];g={};exec(src,g)
T,enc=g['T'],g['enc']
def ex(s):
    s=re.sub(r'%-?\d*s','공손찬',s).replace('%2d','12').replace('%3d','234');return re.sub(r'%-?\d*[du]','12345',s)
w=lambda s:max(g['tw'](re.sub(r'\[(.)\]',r'은',x)) for x in ex(s).split('|'))
c=[o for o in T if o in O and (0x840<=o<0x3a00 or 0x4900<=o<0x57f0) and w(T[o])>=20 and T[o][:1]!='|' and o not in(0x2ec0,0x2f08,0x2f20,0x2f38,0x2f68,0x5440)]
la=lambda r,v:[0x3c000000|r<<16|((v+0x8000)>>16),0x24000000|r<<21|r<<16|(v&0xffff)]
S=[];c=[o for o in c if ('%s' in T[o] or w(T[o])>=22) and not 0x3780<=o<0x3900 and o not in(0x2cec,0x2d00,0x2d1c,0x5540,0x555c)]
for o in c:
    print('%x %d %s'%(o,w(T[o]),T[o]))
    k=[0x27a40010,0x0c000000|(0x80056e8c&0xfffffff)>>2,0x00002821]+la(4,0x80020740)+[0x0c000000|(0x80032b30&0xfffffff)>>2,0x00402821,0x08000000|(0x800207e0&0xfffffff)>>2,0]
    b=struct.pack('<%dI'%(13+len(k)),*[0]*13,*k).ljust(0x80020740-0x800206e8,b'\0')+enc(ex(T[o]))+b'\0'
    assert 0x800206e8+len(b)<0x800207e0,hex(o)
    S+=['load:t3','w:800206e8:'+b.hex(),'-right:15*5','-a:60','-a:5','run:70']
subprocess.run([sys.executable,'tools/par.py','e']+S)
