# 서울 글꼴 3종 · Seoul Display Type

**제작자** KIMKAHYEON

**[웹에서 바로 비교하기](https://web-0.github.io/seoul-display-type/)** · **[세 글꼴 한 번에 다운로드](https://github.com/WEB-0/seoul-display-type/releases/download/v2.002-beta.3/Seoul-Display-2.002-beta.3.zip)** · [릴리스 안내](https://github.com/WEB-0/seoul-display-type/releases/tag/v2.002-beta.3) · [이용 조건](OFL.txt)

**서울물결 · 서울겹선 · 서울접힘**은 현대 한글 11,172자를 지원하는 제목용 글꼴입니다. 한글의 자음과 모음을 받침과 모음 방향에 맞춰 조합하고, 같은 골격에 각기 다른 방식으로 움직임을 더했습니다. 독립 제작한 글꼴로 서울시와 공식 제휴 관계가 없습니다.

![강물에 비친 달, 겹겹이 쌓인 빛, 반으로 접힌 밤을 세 가지 글꼴로 조판한 견본](specimen.png)

| 서체 | 특징 | 설치용 | 웹용 |
| --- | --- | --- | --- |
| 서울물결 · Seoul Ripple | 획마다 간격과 깊이가 달라지는 잔물결 | [OTF](fonts/SeoulRipple-Regular.otf) | [WOFF2](web/SeoulRipple-Regular.woff2) |
| 서울겹선 · Seoul Layers | 오른쪽 위로 포갠 두 겹의 가는 선 | [OTF](fonts/SeoulLayers-Regular.otf) | [WOFF2](web/SeoulLayers-Regular.woff2) |
| 서울접힘 · Seoul Pleat | 획의 가운데를 여섯 면으로 나눈 주름 | [OTF](fonts/SeoulPleat-Regular.otf) | [WOFF2](web/SeoulPleat-Regular.woff2) |

## 써 보기

[글꼴 비교 페이지](https://web-0.github.io/seoul-display-type/)에서 문구를 입력하면 세 글꼴에 동시에 반영됩니다. 크기, 자간, 정렬과 배경색을 바꿔 보세요. 입력 내용은 브라우저 안에서만 처리합니다. 각 글꼴 옆에서 설치용 OTF 또는 웹용 WOFF2를 받을 수 있습니다.

1. 오프라인에서 비교하려면 위 ZIP을 내려받아 압축을 풀고 `index.html`을 브라우저로 여세요. 글꼴 설치 없이 문구와 크기를 바꾸며 비교할 수 있습니다. 같은 폴더에 `web`과 `fonts`를 유지하세요.
2. 데스크톱에서는 `fonts`의 OTF 파일을 설치하고 작업 앱을 다시 여세요. 앱에 따라 한글 또는 영문 이름으로 표시됩니다. 이전 버전이 설치되어 있다면 먼저 비활성화하세요.
3. 세 글꼴 모두 Regular 한 굵기입니다. 화면에서 84~120px로 먼저 시험해 보세요. 얇은 선은 이미지 축소나 인쇄 과정에서 합쳐질 수 있습니다.

## 지원 범위

- 현대 한글 11,172음절 전체(가–힣), 현대 한글 호환 자모 51자(ㄱ–ㅣ)와 조합용 초성 19자, 중성 21자, 종성 27자
- 영문 A–Z, a–z, 숫자, 기본 문장부호, 원화 기호와 화살표, 별과 하트 등 일부 기호
- 한자, 옛한글 전체 조합, 이모지와 확장 라틴 문자는 지원 범위 밖입니다.

## 웹에서 사용하기

웹 페이지와 같은 경로에 `web` 폴더를 두고 다음 예시처럼 사용합니다. 다른 두 글꼴은 표에 있는 이름과 경로로 바꾸세요. 서비스에 글꼴을 포함해 배포할 때는 저작권 표시와 OFL 원문도 함께 제공하세요.

```css
@font-face {
  font-family: "Seoul Ripple";
  src: url("./web/SeoulRipple-Regular.woff2") format("woff2");
  font-weight: 400;
  font-style: normal;
  font-display: swap;
}
h1 { font-family: "Seoul Ripple", sans-serif; font-weight: 400; }
```

## 버전과 피드백

**2.002 Beta 3**에서 서울접힘은 한글의 세로를 10% 줄이고 가로 골격을 4% 넓혔습니다. 서울겹선은 자모의 크기에 맞춰 두 선의 간격을 넓혔습니다. 두 글꼴 모두 영문과 숫자도 함께 다듬었습니다. 서울물결의 윤곽은 그대로입니다.

32px와 100px에서 모든 현대 한글 음절을 렌더링하고, 완성형과 분해형 입력의 조합 결과를 비교했습니다. macOS Core Text와 Chrome에서 예문을 확인했습니다. 모든 음절을 사람이 개별 교정하지는 않았으며 Windows와 편집 앱별 호환성은 추가 검토가 필요합니다. 문제가 있는 글자, 사용 앱과 버전, 글자 크기, 개인정보를 지운 화면 예시를 [이슈](https://github.com/WEB-0/seoul-display-type/issues)에 남겨 주세요.

글꼴 이름과 표현 방향은 KIMKAHYEON이 정했습니다. 글자 윤곽과 제작 코드에 생성형 AI를 활용했습니다. 한글은 자모부터 설계했고, 영문은 이 프로젝트의 초기 시안에서 가져왔습니다. 서울물결은 간판 사진의 물결 표현에서 착안했습니다. 참고 사진과 간판의 상호·로고는 배포물에 포함하지 않았습니다. 제작 과정은 [제작 기록](FONTLOG.txt)과 [빌드 안내](src/BUILD.md)에 정리했습니다.

## 이용 조건

이 프로젝트의 글꼴과 제작 소스, 견본 페이지는 [SIL Open Font License 1.1](OFL.txt)로 배포합니다. 개인·상업 디자인에 사용할 수 있습니다. 글꼴 자체를 단독 판매할 수 없고, 글꼴 파일을 수정하거나 재배포할 때는 원문의 조건을 따라야 합니다. 글꼴을 사용한 일반적인 완성 디자인에는 같은 라이선스를 적용할 의무가 없습니다. 원본과 수정본을 재배포할 때는 저작권 표시와 라이선스 전문을 함께 제공하세요. [공식 FAQ](https://openfontlicense.org/ofl-faq/)

이 글꼴에는 별도의 예약 글꼴 이름을 지정하지 않았습니다. 라이선스는 프로젝트 기여자가 허락할 수 있는 권리 범위에서 적용됩니다.
