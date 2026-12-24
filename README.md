# 삼국지 리턴즈 (PS1) 비공식 한글패치

PS1 일본판 **三國志リターンズ (SLPS-00474)** 비공식 한국어 패치입니다. 모든 문장을 직접 번역했습니다. (v1.0, 2026-12-24)

**[패치 다운로드](../../releases/latest)** · [기술 설명](docs/TECHNICAL.md) · [재빌드](docs/BUILD.md) · [변경 기록](CHANGELOG.md) · [권리 안내](RIGHTS.md)

릴리즈에는 패치 파일 `Sangokushi_Returns_PS1_KO_v1.0.xdelta` (약 12MB, 무압축) 하나만 있습니다. 게임 원본과 완성 이미지는 제공하지 않습니다.

![타이틀](docs/images/01_title.png)

## 게임 소개

『삼국지 리턴즈』(三國志リターンズ)는 코에이(光栄)의 역사 시뮬레이션 「삼국지」 시리즈 **첫 작품(1985년)을 새로 만든 리메이크**입니다. PS1판은 1997년 3월 20일 일본에서 발매되었습니다.

군주가 되어 58개 나라로 나뉜 중국 대륙에서 내정·외교·계략·전쟁으로 천하를 노립니다. 시나리오는 189년 「동탁 타도」부터 215년 「삼국의 시대」까지 5개이고, 최대 8명이 함께 즐길 수 있습니다.

## 적용할 원본

| 항목 | 값 |
| --- | --- |
| 원본 Track 1 크기 | 252,945,840 바이트 |
| 원본 Track 1 MD5 | `80f06c9e5df7778f62197eb37ac2ea1b` |
| 원본 Track 1 SHA-1 | `7c67c26f29abdc29fa2723199fbe1ef9b5c5c44e` |
| 원본 Track 1 SHA-256 | `438e6be14248c1f64d6ba64c2eca0528d367de74cafb9a006996d50af2fbe1da` |
| xdelta 크기 | 12,717,248 바이트 |
| xdelta SHA-256 | `ebf3bcdb0fd082c29663a059bea093cb12d655a6975069d1b24f92c8bd249004` |
| 결과 Track 1 크기 | 252,945,840 바이트 (원본과 같음) |
| 결과 Track 1 MD5 | `a6c27da11a780e0f8d7e616ab482e953` |
| 결과 Track 1 SHA-256 | `64b16eb529c4aea934d41bf509442dbd12f371811471cae8869009aaece315d4` |

## 적용 방법
1. 위 해시와 일치하는 **원본 `.bin`/`.cue`** (트랙 2개)를 준비합니다. CHD·PBP·ECM 등으로 변환한 이미지에는 적용할 수 없습니다.
   ```powershell
   Get-FileHash -Algorithm MD5 -LiteralPath '.\Sangokushi Returns (Japan) (Track 1).bin'
   ```
2. xdeltaUI 같은 도구로 **Track 1** 에 xdelta를 적용합니다. (Patch = xdelta, Source File = 원본 Track 1 BIN, Output File = 새 파일명)
   ```
   xdelta3 -d -s "Sangokushi Returns (Japan) (Track 1).bin" Sangokushi_Returns_PS1_KO_v1.0.xdelta "Sangokushi Returns (Korean) (Track 1).bin"
   ```
3. Track 2(음악)는 원본을 그대로 씁니다. 결과 파일을 원본과 같은 폴더에 두세요.
4. 원본 `.cue` 를 복사해 이름을 바꾸고, 첫 번째 `FILE "..."` 줄만 새 Track 1 파일명으로 고칩니다.
5. 만들어진 `.cue` 를 DuckStation 등 PS1 에뮬레이터에서 실행합니다.

원본에서 만든 **상태저장(세이브 스테이트)** 은 불러오지 마세요. 이어 하기는 게임 안 메모리 카드 저장을 쓰세요.

## 한글화 범위
- 명령·대사·조언·사건 안내문 전체 직접 번역 (기계 번역 사용하지 않음)
- 메뉴·목록·정보·저장 화면, 시나리오 5개와 승리 조건, 주(州)별 해설
- 군주·무장·지명
- 이름 뒤의 조사(은/는, 이/가, 을/를 등)를 받침에 맞게 자동으로 고름
- 단추·표식·지도 등 그림 글자 (원본 글자의 위치·크기를 재서 다시 그림)
- 오프닝·엔딩과 다른 게임 소개 영상의 글자, 「삼국무쌍」 소개 영상 한글 자막
- 글꼴: 갈무리. 늘리거나 줄이지 않고 원래 크기로만 사용

### 그대로 둔 것
- 타이틀 로고는 가리지 않고, 위쪽 빈 곳에 작게 「삼국지 리턴즈」를 넣었습니다.
- 음성·음악, 영문 표기와 저작권 표기는 원본 그대로입니다.
- 메모리 카드 관리 화면(본체)에 보이는 저장 파일 이름은 본체가 한글을 표시하지 못해 원래 글자로 두었습니다.

## 확인 범위와 알려진 한계
- 원본 → xdelta → 결과가 바이트 단위로 같고, 전체 섹터의 오류 검사도 통과했습니다.
- 에뮬레이터에서 치트를 써 가며 시나리오 1~5 시작과 진행, 인사·군사·내정·외교·상인·밀계·방랑·위임, 전투, 저장과 불러오기, 2인 플레이, 승리·패배 화면을 확인했습니다.
- **처음부터 끝까지 정상적으로 이어서 플레이하지는 않았습니다.** 화면으로 못 본 문구는 폭을 자동 검사했습니다.
- 확인 뒤에도 문구를 조금씩 고쳤으며, 최종판으로 위 항목을 모두 다시 돌려 보지는 않았습니다.
- 1998년에 다시 나온 「코에이 정번 시리즈」판(SLPM-86171)은 확인하지 않았습니다. 위 해시와 같은 이미지에만 적용하세요.
- **PS1 실기에서는 확인하지 않았습니다.**

문제를 발견하면 Issues에 상황과 화면을 함께 알려 주세요.

## 스크린샷
| | |
| --- | --- |
| ![시작 메뉴](docs/images/02_menu.png)<br>시작 메뉴 | ![시나리오 선택](docs/images/03_scenario.png)<br>시나리오 선택 |
| ![승리 조건](docs/images/04_victory.png)<br>승리 조건 | ![군주 선택](docs/images/05_lord.png)<br>군주 선택 |
| ![능력치 정하기](docs/images/06_stats.png)<br>능력치 정하기 | ![전략 화면](docs/images/07_map.png)<br>전략 화면 |
| ![군사 명령](docs/images/08_command.png)<br>군사 명령 | ![영지 정보](docs/images/09_land.png)<br>영지 정보 |
| ![무장 정보](docs/images/10_officer.png)<br>무장 정보 | ![주별 해설](docs/images/11_province.png)<br>주별 해설 |
| ![외교 사자 선택](docs/images/12_diplomacy.png)<br>외교 사자 선택 | ![사자의 요청 (2인 플레이)](docs/images/13_envoy.png)<br>사자의 요청 (2인 플레이) |
| ![징병](docs/images/14_recruit.png)<br>징병 | ![전투 배치](docs/images/15_deploy.png)<br>전투 배치 |
| ![전투 명령](docs/images/16_battle.png)<br>전투 명령 | ![영상 자막 「삼국무쌍」 소개](docs/images/17_movie.png)<br>영상 자막 「삼국무쌍」 소개 |
| ![승리 화면](docs/images/18_ending.png)<br>승리 화면 |  |

## 재빌드
번역문(`text/ko`)과 제작 도구(`tools`)를 공개합니다. 방법은 [docs/BUILD.md](docs/BUILD.md), 글꼴은 [docs/FONT_CREDITS.md](docs/FONT_CREDITS.md)를 보세요. 게임 원본·일본어 원문·글꼴 파일은 넣지 않았습니다.
