# SD전국전2 천하통일편 비공식 한글패치

게임보이 일본판 **SD전국전2 천하통일편 (SD戦国伝2 天下統一編, 반다이 1992)** 비공식 한국어 패치입니다. 이 저장소에는 제작 도구와 번역, 기술 문서만 있고, 패치 파일(xdelta)은 [Releases](../../releases)에서 받을 수 있습니다. 게임 원본과 일본어 원문은 포함하지 않습니다. 모든 문장은 직접 번역했습니다.

![타이틀](docs/images/01_title.png)

## 게임 소개
『SD전국전2 천하통일편』은 반다이가 1992년 초에 일본에서 발매한 게임보이용 게임입니다. SD건담 무사 시리즈를 바탕으로 합니다.

플레이어는 건담군을 이끌고 암황제군과 싸웁니다. 1화 「자쿠 삼형제」부터 12화 「어둠의 공포」까지 전편·후편을 합쳐 17개 장을 차례로 돌파합니다.

지도에서는 부대를 번갈아 움직이며 이동·보급·솔라레이 명령을 내리고, 적 부대와 맞닿으면 제한 시간 30초의 실시간 전투로 넘어갑니다. 봉기, 천재지변, 원군 같은 사건도 끼어듭니다. 통신 케이블로 2인 대전도 할 수 있습니다.

## 적용 방법
1. 아래 해시와 일치하는 **원본 `SD Sengokuden 2 - Tenka Touitsu Hen (Japan).gb`**를 준비합니다. 256KB 파일이고, 파일명이 달라도 내용이 같으면 됩니다.
   - PowerShell: `Get-FileHash -Algorithm MD5 -LiteralPath '.\SD Sengokuden 2 - Tenka Touitsu Hen (Japan).gb'`
2. xdeltaUI 같은 도구로 원본에 `SD_Sengokuden2_GB_KO_v1.0.xdelta`를 적용합니다. (Patch = xdelta, Source File = 원본 ROM, Output File = 새 파일명)
   - 명령줄: `xdelta3 -d -s "SD Sengokuden 2 - Tenka Touitsu Hen (Japan).gb" SD_Sengokuden2_GB_KO_v1.0.xdelta "SD Sengokuden 2 - Tenka Touitsu Hen (Korean).gb"`
3. 만들어진 ROM을 게임보이 에뮬레이터에서 실행합니다.

| 항목 | 값 |
| --- | --- |
| 원본 ROM 크기 | 262,144 바이트 |
| 원본 ROM CRC32 | `5b7c6faa` |
| 원본 ROM MD5 | `27b8724d17aaba0ffb4d3b8d79cde2ac` |
| 원본 ROM SHA-1 | `4494a8a9f960c55b056b12d2d2760cc976e36e17` |
| 원본 ROM SHA-256 | `217d12577ff95331768a7eb072e92a76c8718352a58b80605de28e354c073608` |
| xdelta 크기 | 16,890 바이트 |
| xdelta SHA-256 | `08a393473b0dba1db93ae055b2d9df253dfe58414a8d0d623c8bc307caff4891` |
| 결과 ROM 크기 | 262,144 바이트 |
| 결과 ROM MD5 | `4fcdc0014774fb4e65ebeb2df3e8fa69` |
| 결과 ROM SHA-256 | `5467be87122e2d5a51b78179ceeb237641526943353d12315641988a91403831` |

## 주의
- 원본에서 만든 **상태저장**(세이브 스테이트)은 글자가 깨질 수 있으니 쓰지 마세요. 게임 안의 **배터리 세이브**는 저장 형식을 바꾸지 않았습니다.
- ROM 크기와 카트리지 종류(MBC2+배터리)는 원본과 같습니다.
- xdelta는 압축하지 않은 형식(`-0`)입니다.

## 한글화 내용
- 승리·패배·사건·두목 대결·통신 대전 문장 전체
- 12화 17개 장의 제목과 성적표
- 부대 이름 47칸, 무기 이름, 지도 메뉴와 정보창
- 대전 메뉴와 맵 이름
- 숨은 화면: 뮤직 컬렉션, 무사의 편지
- 그림 글자: 승리·패배·원군·봉기·천재지변·가교·완성·고마우셔라·용/비·완, 지도 정보창의 큰 글자(원본 위치와 크기에 맞춤)
- 타이틀: 원본 로고를 가리지 않게 아래에 작은 한글 자막, 시작 미닫이문의 로고 위에 「건담」
- 글꼴: 본문 **갈무리7**(8px), 그림 글자 **서울한강체 EB**

## 그대로 둔 것
타이틀 로고와 미닫이문의 건담 로고, 제작사 표기, 원본부터 영어인 표시(HP, TIME, LIFE, CONTINUE/END, WIN!!, LOST!! 등), 음악·효과음은 원본 그대로입니다.

## 검증 범위
PyBoy 에뮬레이터로 확인했습니다.
- 1화부터 12화 후편, 엔딩, 엔딩 뒤 성적표까지 이어서 확인했습니다. 장마다 치트로 승리 처리해 넘긴 것이며, 처음부터 끝까지 실제로 이겨서 진행한 것은 아닙니다.
- 문장 전체와 그림 글자, 부대 이름을 화면에 띄워 확인했습니다. 드문 사건 화면은 도구로 바로 불러왔습니다.
- 17개 장에서 원본과 한글판을 같은 조작으로 나란히 돌려 비교했습니다. 15개 장은 게임 상태가 끝까지 같았고, 나머지 두 장은 전투가 시작된 뒤 난수가 달라지면서 갈라졌습니다.
- 저장한 뒤 초기화하고 이어하기로 불러오는 것을 확인했습니다.
- 에뮬레이터 두 대를 이어 2인용을 확인했습니다. 한글판끼리도, 한글판과 원본을 섞어도 진행됐습니다.
- 게임보이 실기와 플래시 카트리지에서는 직접 돌려 보지 못했습니다.

문제를 발견하면 Issues에 알려 주세요. 스크린샷을 함께 올려 주시면 빨리 고칠 수 있습니다.

## 스크린샷
| | |
| --- | --- |
| ![장 제목](docs/images/02_chapter.png)<br>장 제목 | ![지도와 차례 표시](docs/images/03_map.png)<br>지도와 차례 표시 |
| ![부대 명령](docs/images/04_command.png)<br>부대 명령 | ![전투](docs/images/05_battle.png)<br>전투 |
| ![봉기](docs/images/06_revolt.png)<br>봉기 | ![천재지변](docs/images/07_disaster.png)<br>천재지변 |
| ![신의 은총](docs/images/08_blessing.png)<br>신의 은총 | ![원군](docs/images/09_reinforce.png)<br>원군 |
| ![가교](docs/images/10_bridge.png)<br>가교 | ![승리](docs/images/11_victory.png)<br>승리 |
| ![두목 대결](docs/images/12_boss.png)<br>두목 대결 | ![엔딩](docs/images/13_ending.png)<br>엔딩 |
| ![성적표](docs/images/14_score.png)<br>성적표 | ![2인 승부의 부대 선택](docs/images/15_versus.png)<br>2인 승부의 부대 선택 |

사건·승리·두목 대결·성적표 화면은 확인용 도구와 치트로 불러온 것이라 수치가 실제 플레이와 다를 수 있습니다.

## 숨은 화면
- A와 위를 누른 채 켜기: 무사의 편지
- B와 위를 누른 채 켜기: 뮤직 컬렉션

## 문서
- [CHANGELOG.md](CHANGELOG.md) — 변경 기록
- [docs/TECHNICAL.md](docs/TECHNICAL.md) — ROM 구조와 한글화 방법
- [docs/BUILD.md](docs/BUILD.md) — 직접 빌드하는 방법
- [docs/FONT_CREDITS.md](docs/FONT_CREDITS.md) — 글꼴
- [RIGHTS.md](RIGHTS.md) — 권리 및 외부 자료
