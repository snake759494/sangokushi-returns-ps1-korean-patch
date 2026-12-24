"""build.py : 번역(work/tr) → 실행 파일 work/new/SLPS_004.74. 검사 결과를 출력"""
import sys,re,struct,os;sys.path.insert(0,'tools')
import txt,dz,textwrap
from collections import Counter
from kofont import glyph
from keystone import Ks,KS_ARCH_MIPS,KS_MODE_MIPS32,KS_MODE_LITTLE_ENDIAN
B=dz.B;src=dz.d;D=bytearray(src)
FONT=0x780fc;TAB=0x8069c;NG=1069;NAME=0x73c0c
JO=['은','이','을','과','으','ㅣ']            # 표식 [은] [이] [을] [과] [으](로) [ㅣ](서술격)
PAIR=['은는','이가','을를','과와','으','이']
def load():
    T={}
    for f in ('a','b','c'):
        p='work/tr/%s.txt'%f
        if os.path.exists(p):
            for l in open(p,encoding='utf8'):
                l=l.rstrip('\n')
                if '|' in l: k,v=l.split('|',1);T[int(k,16)]=v
    return T
def w(c): return 1 if ord(c)<0x7f else 2
def tw(s):
    s=re.sub(r'¤C\d','',s);return sum(map(w,s))
def wrap(s,W=34):
    out=[]
    for k,p in enumerate(s.split('¶')):
        cur='  ' if k==0 else '  '
        first=True
        for wd in p.split(' '):
            t=cur+('' if first else ' ')+wd
            if tw(t)>W: out.append(cur);cur=wd
            else: cur=t
            first=False
        out.append(cur)
    return '|'.join(out)
T=load();NM=open('work/tr/names.txt',encoding='utf8').read().split()
PV={0x765f8:'유주',0x76605:'기주',0x76612:'연주',0x7661f:'청주',0x7662c:'서주',0x76639:'예주',0x76646:'대주',0x76653:'병주',0x76660:'사례',0x7666d:'옹주',0x7667a:'량주',0x76687:'양주',0x76694:'형주',0x766a1:'익주',0x766ae:'교주'}
for k in T:
    if T[k].startswith('~'): T[k]=wrap(T[k][1:])
# ---- 이름 위의 작은 일본어 독음(반각 가나 8바이트)은 비움
for i in range(256): D[NAME-8+20*i:NAME+20*i]=bytes(8)
for a in PV: D[a-8:a]=bytes(8)
# ---- 글자 배정
han=Counter()
for s in list(T.values())+NM+list(PV.values())+[''.join(PAIR)]:
    for c in re.sub(r'\[.\]','',s):
        if '가'<=c<='힣': han[c]+=1
def cls(c): j=(ord(c)-0xac00)%28;return 0 if j==0 else 1 if j==8 else 2
TR=list(range(0x40,0x7f))+list(range(0x80,0xfd))
LEAD={0:[0x88,0x89,0x8a],1:[0x8b],2:[0x8c,0x8d,0x8e,0x8f,0x90]}
code={}
for k in LEAD:
    it=iter((a<<8)|b for a in LEAD[k] for b in TR)
    for c in sorted(c for c in han if cls(c)==k): code[c]=next(it)
t0=list(struct.unpack_from('<%dH'%NG,src,TAB));keep=[x for x in t0 if x<0x8280]   # 기호·숫자·로마자
order=[c for c,_ in han.most_common()]
tab=keep[:1]+[code[c] for c in order]+keep[1:]
assert len(tab)<=NG,len(tab)
FREE=FONT+32*len(tab);FEND=FONT+32*NG
D[FREE:FEND]=bytes(FEND-FREE)
inv={v:k for k,v in code.items()}
for i,c in enumerate(tab):
    if c in inv:
        g=glyph(inv[c]);b=bytearray()      # 갈무리14는 1~14줄을 써서 15줄 칸에 꼭 맞음(내리면 아랫줄이 잘림)
        for r in range(15): 
            v=0
            for x in range(16):
                if g[r,x]: v|=1<<(15-x)
            b+=v.to_bytes(2,'big')
        D[FONT+32*i:FONT+32*i+32]=bytes(b)+b'\0\0'
    else:
        j=t0.index(c);D[FONT+32*i:FONT+32*i+32]=src[FONT+32*j:FONT+32*j+32]
struct.pack_into('<%dH'%NG,D,TAB,*(tab+[0]*(NG-len(tab))))
bad=Counter()
def enc(s):
    o=bytearray();i=0
    while i<len(s):
        c=s[i]
        if c=='[' and s[i+2:i+3]==']' and s[i+1] in JO: o+=bytes([1,0x30+JO.index(s[i+1])]);i+=3;continue
        i+=1
        if c=='|': o.append(10)
        elif c=='¤': o.append(0x1b)
        elif c in code: o+=code[c].to_bytes(2,'big')
        elif ' '<=c<='~':
            o.append(ord(c))
        else:
            v=c.encode('cp932');o+=v
            if int.from_bytes(v,'big') not in keep: bad[c]+=1
    return bytes(o)
# ---- 문자열 배치
O,R=txt.rows();rep=[]
pool={0:[],1:[]};item=[]
def seg(o): return 0 if o<0x8000 else 1
J=re.compile(r'[^\x00-\x7f]')
for o,(b,t) in O.items():
    if o not in T: continue
    pool[seg(o)].append([o,(o+len(b)+4)&~3])
    item.append((o,enc(T[o])))
for k in pool:
    p=sorted(pool[k]);m=[]
    for a,e in p:
        assert not any(src[o] for o in range(a+len(O[a][0]),e)),hex(a)
        if m and m[-1][1]==a: m[-1][1]=e
        else: m.append([a,e])
    pool[k]=m
    for a,e in m: D[a:e]=bytes(e-a)
done={};over=[]
# 글자처럼 보여도 lw/lh/lb로 읽히면 숫자 값 : 번역 금지 (993c0 = 저장 크기 0x4783)
for o in T: assert not any(r[0]=='i' and r[3]!=9 for r in R.get(o,[])),('숫자 값을 번역함',hex(o))
def setref(o,na):
    for r in R[o]:
        if r[0]=='w' and FONT<=r[1]<TAB+2*NG: continue      # 글꼴 자료가 우연히 같은 값
        if r[0]=='w': struct.pack_into('<I',D,r[1],na+B);continue
        _,a,l,op=r;v=na+B;hi=(v+0x8000)>>16
        x=struct.unpack_from('<I',D,a)[0]
        if x>>16==0x279c: continue      # gp 설정(주소가 첫 문자열과 같음)
        lw=struct.unpack_from('<I',D,l)[0]
        if (lw&0xffff)!=hi: raise SystemExit('상위 주소 다름 %x'%o)
        struct.pack_into('<I',D,a,(x&0xffff0000)|(v&0xffff))
for o,b in sorted(item,key=lambda x:-len(x[1])):
    s=seg(o)
    if (s,b) not in done:
        n=(len(b)+4)&~3
        c=[q for q in pool[s] if q[1]-q[0]>=n]
        if not c: over.append((o,b));continue
        q=min(c,key=lambda q:q[1]-q[0]);D[q[0]:q[0]+len(b)]=b;done[s,b]=q[0];q[0]+=n
    setref(o,done[s,b])
print('글자',len(han),'칸',len(tab),'/',NG,'빈 글꼴 영역',FEND-FREE,'문자열 남은 공간',[sum(e-a for a,e in pool[k]) for k in pool],'넘침',len(over),[hex(o) for o,b in over])
if bad: print('글꼴에 없는 글자',dict(bad))
# ---- 이름·주
for i,n in enumerate(NM):
    o=NAME+20*i;e=src.index(b'\0',o);b=enc(n);assert len(b)<=max(6,e-o);D[o:o+max(e-o,len(b))]=b.ljust(e-o,b'\0')
for o,n in PV.items(): D[o:o+4]=enc(n)
# ---- 제목(메모리카드) : BIOS 화면용이라 전각 로마자
b='ＳＡＭＧＵＫＪＩ　ＲＥＴ　'.encode('cp932');assert len(b)<=27 and 0x62c4 not in T;D[0x62c4:0x62e0]=b.ljust(28,b'\0')
# ---- 조사 코드
P=(FREE+3)&~3;V=P+B
def asm(s,a):
    ks=Ks(KS_ARCH_MIPS,KS_MODE_MIPS32|KS_MODE_LITTLE_ENDIAN)
    return bytes(ks.asm('.set noreorder\n.set noat\n'+s,a)[0])
tb=b''.join(enc(p).ljust(4,b'\0') for p in PAIR)      # 받침 있음 / 없음
dg=bytes([2,1,0,2,0,0,2,1,1,0,0,0])                    # 숫자 읽기 받침
DATA=V;PTR=V+0x28;BUF=V+0x30;CODE=BUF+0x600
D[P:P+0x28]=(tb+dg).ljust(0x28,b'\0')
hl=lambda a:((a+0x8000)>>16,((a&0xffff)^0x8000)-0x8000)
def la(r,a): h,l=hl(a);return 'lui %s,0x%x\naddiu %s,%s,%d\n'%(r,h,r,r,l)
ORG=0x800569f4;w0,w1=struct.unpack_from('<2I',src,ORG-B)
put=asm(la('$v1',PTR)+'lw $v0,0($v1)\nnop\nsb $a0,0($v0)\naddiu $v0,$v0,1\njr $ra\nsw $v0,0($v1)\n',CODE)
TRP=CODE+len(put);trp=struct.pack('<4I',w0,0x08000000|((ORG+8)&0xfffffff)>>2,w1,0)
FN=TRP+16
fn=asm('addiu $sp,$sp,-0x30\nsw $ra,0x2c($sp)\nsw $s0,0x28($sp)\nsw $s1,0x24($sp)\nsw $s2,0x20($sp)\nmove $s0,$a0\n'
 +la('$v0',BUF)+la('$v1',PTR)+'sw $v0,0($v1)\n'+la('$a0',CODE)+f'jal 0x{TRP:x}\nnop\n'
 +la('$v1',PTR)+'lw $v0,0($v1)\nnop\nsb $zero,0($v0)\n'
 # 조사: t0 읽기 t1 쓰기 t2 마지막 받침 종류
 +la('$t0',BUF)+'move $t1,$t0\nmove $t2,$zero\n'+la('$t6',DATA)+'''
loop: lbu $a0,0($t0)
nop
beqz $a0,fin
addiu $v0,$a0,-1
beqz $v0,mark
addiu $v0,$a0,-0x1b
beqz $v0,esc
addiu $v0,$a0,-0x30
sltiu $v1,$v0,10
bnez $v1,dig
sltiu $v1,$a0,0x81
bnez $v1,one
nop
lbu $v1,1($t0)
addiu $t0,$t0,2
sb $a0,0($t1)
sb $v1,1($t1)
addiu $t1,$t1,2
addiu $v0,$a0,-0x82
beqz $v0,zen
addiu $v0,$a0,-0x88
sltiu $v1,$v0,9
beqz $v1,loop
sltiu $v1,$v0,3
bnez $v1,loop
move $t2,$zero
sltiu $v1,$v0,4
bnez $v1,loop
ori $t2,$zero,1
b loop
ori $t2,$zero,2
zen: lbu $v0,-1($t0)
nop
addiu $v0,$v0,-0x4f
sltiu $v1,$v0,10
beqz $v1,loop
addu $v0,$v0,$t6
b loop
lbu $t2,24($v0)
esc: lbu $v0,1($t0)
lbu $v1,2($t0)
addiu $t0,$t0,3
sb $a0,0($t1)
sb $v0,1($t1)
sb $v1,2($t1)
b loop
addiu $t1,$t1,3
dig: addu $v0,$v0,$t6
lbu $t2,24($v0)
one: sb $a0,0($t1)
addiu $t0,$t0,1
b loop
addiu $t1,$t1,1
mark: lbu $v0,1($t0)
addiu $t0,$t0,2
addiu $v0,$v0,-0x30
addiu $v1,$v0,-4
bnez $v1,nl
sll $v1,$v0,2
addiu $a1,$t2,-1
beqz $a1,loop
nop
nl: bnez $t2,cp
addu $v1,$v1,$t6
addiu $v1,$v1,2
cp: lbu $v0,0($v1)
lbu $a1,1($v1)
beqz $v0,loop
nop
sb $v0,0($t1)
sb $a1,1($t1)
b loop
addiu $t1,$t1,2
fin: sb $zero,0($t1)
'''+la('$s1',BUF)+'''move $s2,$zero
out: lbu $a0,0($s1)
nop
beqz $a0,end
addiu $s1,$s1,1
jalr $s0
addiu $s2,$s2,1
b out
nop
end: move $v0,$s2
lw $ra,0x2c($sp)
lw $s0,0x28($sp)
lw $s1,0x24($sp)
lw $s2,0x20($sp)
jr $ra
addiu $sp,$sp,0x30
''',FN)
blob=put+trp+fn
assert CODE-B+len(blob)<=FEND,'코드 공간'
D[CODE-B:CODE-B+len(blob)]=blob
D[ORG-B:ORG-B+8]=struct.pack('<2I',0x08000000|(FN&0xfffffff)>>2,0)
print('코드 끝',hex(CODE-B+len(blob)),'한계',hex(FEND))
os.makedirs('work/new',exist_ok=True);open('work/new/SLPS_004.74','wb').write(D)
# ---- 폭 검사
if '-w' in sys.argv:
    n=0
    for o in sorted(T):
        if o not in O: continue
        a=O[o][1].split('|');b=re.sub(r'\[ㅣ\]|\[으\]','',re.sub(r'\[[은이을과]\]','은',T[o])).split('|')
        A=max(map(tw,a));C=max(map(tw,b))
        if C>A or len(b)>len(a): n+=1;print('%x %d→%d 줄%d→%d %s'%(o,A,C,len(a),len(b),T[o]))
    print(n)
