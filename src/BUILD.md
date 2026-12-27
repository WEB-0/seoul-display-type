# 글꼴 빌드 및 검사

Python 3.14 환경에서 검증했습니다. 아래 명령은 저장소 최상위 폴더에서 실행합니다. 빌드하면 fonts 및 web 아래의 같은 이름 파일이 갱신됩니다. 편집 중인 파일은 별도로 보관하세요.

```sh
python3 -m venv .venv
.venv/bin/python -m pip install -r src/requirements.txt
.venv/bin/python src/build.py
.venv/bin/python src/check.py
```

- `hangul.py`에는 자모의 기본 획, 복합 모음과 겹받침, 모음 방향과 종성에 따른 위치·크기 규칙이 들어 있습니다.
- `effects.py`는 물결, 두 겹의 윤곽, 여섯 면의 접힘을 만들고 CFF 경로로 변환합니다.
- `Ripple.json`, `Layers.json`, `Pleat.json`의 첫 항목은 영문 및 기호별 문자 코드, 글자 폭, 왼쪽 여백, Type 2 경로 명령입니다. 두 번째 항목은 자간 규칙입니다. 1.010 시안에서 출발해 서울접힘과 서울겹선의 영문 윤곽과 자간을 2.002에서 갱신했습니다.
- `build.py`는 이 데이터를 모아 한글 음절별로 필요한 조합을 만들고, 반복되는 조각을 CFF 하위 루틴으로 공유합니다. 한 종만 빌드하려면 `--family Ripple`, `--family Layers`, `--family Pleat` 중 하나를 사용하세요.
- `check.py`는 OTF·WOFF2의 구조와 주요 테이블, 11,172음절과 자모의 문자 매핑, HarfBuzz 조합, FreeType 출력의 누락·중복을 검사합니다. 서울접힘과 서울겹선은 자모 윤곽이 다른 자모와 겹치는지도 검사합니다. 환경에 따라 FreeType 공유 라이브러리를 별도 설치해야 할 수 있습니다.
- `OFL.txt` 첫 줄을 글꼴의 저작권 표시로 사용합니다. 기존 저작권 표시를 보존하세요. 제작사와 디자이너 항목에는 한국어와 영어 모두 KIMKAHYEON을 기록하고 두 형식을 검사합니다. 이 저장소의 글꼴 및 빌드 코드에 적용되는 라이선스는 [SIL OFL 1.1](../OFL.txt)입니다.
