"""txt.py : 실행 파일의 문자열 목록과 참조. rows() → [(파일오프셋, 바이트, 표기)], refs → {오프셋:[('i',코드오프셋,lui오프셋,op)|('w',오프셋)]}"""
import sys,re,struct;sys.path.insert(0,'tools');import dz
d=dz.d;B=dz.B
GJ=dict(zip([0xeb9f,0xeba0,0xeba1,0xeba2,0xeba3,0xeba5,0xeba6,0xeba7,0xeba8,0xeba9,0xebaa,0xebab,0xebac,0xebad,0xebae,0xebaf,0xebb0,0xebb1,0xebb3,0xebb4,0xebb5,0xebb6,0xebb7,0xebb8,0xebb9,0xebba,0xebbc,0xebc0,0xebc3,0xebc4,0xebec],'瓚昱彧郃蒯傕邕汜詡鄧兗龐繇邈騭畯闞玠邢歆闓禕譙琬郝琮褚琦并璝毗'))
GJ[0xebfb]='⑴';GJ[0xebfc]='⑵'
def dec(b):
    o='';i=0
    while i<len(b):
        c=b[i]
        if 0x81<=c<=0x9f or 0xe0<=c<=0xfc:
            w=b[i:i+2]
            if len(w)<2: return None
            v=w[0]<<8|w[1]
            if v in GJ:o+=GJ[v]
            else:
                try:o+=w.decode('cp932')
                except: return None
            i+=2
        elif c==10:o+='|';i+=1
        elif c==0x1b:o+='¤';i+=1
        elif 0x20<=c<0x7f:o+=chr(c);i+=1
        elif 0xa1<=c<=0xdf:o+=bytes([c]).decode('cp932');i+=1
        else: return None
    return o
def refs():
    R={}
    for a,op,v,l in dz.scan():
        R.setdefault(v-B,[]).append(('i',a-B,l-B if l else 0,op))
    for i in range(0x200,len(dz.W)):
        v=dz.W[i]-B
        if 0x800<=v<len(d): R.setdefault(v,[]).append(('w',4*i))
    return R
SEG=[(0x800,0x6600),(0x98900,0x99500)]
def rows():
    R=refs();out={}
    J=re.compile(rb'[\x81-\x9f\xe0-\xea][\x40-\xfc]|\xeb[\xfb\xfc]')
    for lo,hi in SEG:
        o=lo
        while o<hi:
            if d[o]==0: o+=1;continue
            e=d.find(b'\0',o)
            # 참조가 있는 시작점(4바이트 정렬)만 우선, 없으면 정렬 위치
            if o%4==0:
                t=dec(d[o:e])
                if t and J.search(d[o:e]) and len(d[o:e])>=2: out[o]=(d[o:e],t)
                elif o in R and t and len(t)>=2 : out[o]=(d[o:e],t)
                elif t is None:
                    o+=4;continue
            o=e if o%4==0 else o+1
    return out,R
if __name__=='__main__':
    O,R=rows();n=0
    for o in sorted(O):
        b,t=O[o];r=R.get(o,[])
        print('%x|%d|%s|%s'%(o,len(b),''.join('w' if x[0]=='w' else 'i' if x[2] else 'g' for x in r) or '-',t))
