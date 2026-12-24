"""iso.Disc을 (이름,lba,크기) 세 값으로 감싼 것"""
from iso import Disc as _D
class Disc(_D):
    def walk(s): return [(n.lstrip('/'),l,z) for n,l,z,a,b in _D.walk(s)]
def src(): return 'Sangokushi Returns (Japan) (Track 1).bin'
