# 직접 빌드하기

## 준비물
- 원본 디스크 이미지(README의 해시와 일치). 원본이 있는 폴더에 이 저장소의 `tools` 를 두고, 모든 명령은 그 폴더에서 실행합니다.
- Python 3.12 이상, `pip install pillow numpy scipy opencv-python capstone keystone-engine`
- 글꼴: `FONT_CREDITS.md` 참고
- xdelta3

## 번역문
`text/ko` 의 `a.txt`, `b.txt`, `c.txt`, `names.txt` 를 `work/tr/` 에 둡니다. 형식은 `파일오프셋|본문` 이고 나중 파일이 우선합니다. `|` 는 줄바꿈, `[은][이][을][과][으][ㅣ]` 는 받침에 따라 고르는 조사입니다.

## 순서
1. 원본의 `SLPS_004.74` 와 `STILL/*.BIN` 을 `work/ex/` 에 추출 (`iso.py` 의 `Disc` 사용)
2. `marker.py`, `initk.py`, `mapk.py`, `logok.py`, `hexk.py`, `introk.py` — 그림 글자
3. `moviek.py` — 영상 글자와 자막
4. `build.py` — 실행 파일 (`-w` 는 문장 폭 출력)
5. `disk.py -n` — 원본을 복사해 한글판 Track 1 작성
6. `chk.py` — 전체 섹터의 오류 검사와 바뀐 파일 목록
7. `xdelta3 -e -0 -S none -f -s 원본.bin 결과.bin 패치.xdelta`

## 검수 도구
- `host.py`, `boot.py`, `emu.py`, `s.py`, `p.py`, `par.py` — 에뮬레이터 코어를 화면 없이 띄워 키 입력·메모리 접근·화면 저장. 코어 위치는 환경변수 `CORE` 로 지정
- `mk.py` — 이름을 세 글자로 늘린 시험 상태 만들기
- `adv.py`, `evt.py` — 조언·사건 문장을 강제로 띄우기

도구는 제작 과정에서 쓴 그대로라 다른 환경에서는 손질이 필요할 수 있습니다.
