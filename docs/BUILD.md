# 빌드 방법

글꼴 파일과 원본 ROM은 저장소에 없으므로 아래처럼 준비합니다.

## 준비
- Python 3.11 이상, Pillow, NumPy
- 원본 `SD Sengokuden 2 - Tenka Touitsu Hen (Japan).gb`(README의 해시와 일치)를 저장소 맨 위 폴더에 둡니다.
- `tools/font/`에 `Galmuri7.bdf`를, 저장소 맨 위 폴더에 `SeoulHangangEB.ttf`를 둡니다.

## 순서
1. `cd tools`
2. `python build.py` → 저장소 맨 위 폴더에 `SD Sengokuden 2 - Tenka Touitsu Hen (Korean).gb`를 만듭니다. MD5가 README의 결과 ROM과 같아야 합니다.
3. 차분 파일: `xdelta3 -e -f -0 -A= -s "SD Sengokuden 2 - Tenka Touitsu Hen (Japan).gb" "SD Sengokuden 2 - Tenka Touitsu Hen (Korean).gb" SD_Sengokuden2_GB_KO_v1.0.xdelta`

## 파일
- `ko.py` — 번역(문장 위치와 한국어)
- `build.py` — 전체 빌드(한글 표시 루틴 포함), `asm.py` — 간단한 SM83 어셈블러
- `gfx.py` — 그림 글자와 타이틀 자막(바탕은 원본 ROM에서 읽음)
- `res.py`, `ext.py`, `jis.py`, `table.py` — 원본 자원·문장 해석
- `gbdis.py`, `lst.py` — SM83 디스어셈블러
