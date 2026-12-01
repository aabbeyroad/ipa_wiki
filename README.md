# IPA WIKI

인천항과 인천항만공사의 공개 정보를 빠르게 검색하고 원문 출처를 확인할 수 있는 로컬 HTML 애플리케이션입니다.

## MVP 원칙

- 공개 자료만 수집합니다.
- 모든 검색 결과에 원문 링크와 게시일을 표시합니다.
- RSS와 공공데이터 OpenAPI를 우선 사용하고, 허용된 공개 웹페이지만 보조적으로 색인합니다.
- `robots.txt`, 저작권 정책, 공공데이터 이용조건을 준수합니다.
- MVP에서는 AI 연결을 구현하지 않고 공개자료 검색 품질에 집중합니다.
- 게시글 본문뿐 아니라 PDF, HWP/HWPX, XLS/XLSX 공개 첨부파일도 색인합니다.

## 1차 사용자 기능

1. 인천항·IPA 통합검색
2. 최신 공지·보도자료·항만통계 보기
3. 검색 결과의 게시일·출처·원문 링크 확인
4. 분류·RSS 출처 필터
5. RSS 16종·OpenAPI 46종 자료 메뉴
6. PC·태블릿·스마트폰 반응형 화면

## 데이터 수집 우선순위

1. IPA 공식 RSS 16종
2. 공공데이터포털의 인천항만공사 OpenAPI와 파일데이터
3. IPA 사이트맵에 포함된 허용된 공개 페이지

홈페이지의 `/search/` 경로는 `robots.txt`에서 수집이 제한되어 사용하지 않습니다.

## 문서

- [제품 요구사항](docs/product-requirements.md)
- [데이터 소스](docs/data-sources.md)
- [OAuth 및 AI 연결 정책](docs/oauth-and-ai-providers.md)
- [초기 아키텍처](docs/architecture.md)
- [로드맵](docs/roadmap.md)
- [결정 기록](docs/decisions.md)

## 현재 상태

설치나 서버 없이 실행되는 정적 HTML 검색 화면과 GitHub에서 자동 갱신되는 공개자료 색인을 구현했습니다.

## 로컬 실행

### PC

1. 저장소의 ZIP 파일을 내려받아 압축을 풉니다.
2. 루트의 `index.html`을 더블클릭합니다.

### 스마트폰·태블릿

1. GitHub의 코드 미리보기 화면이 아니라 `index.html` 파일을 기기에 다운로드합니다.
2. 파일 앱에서 `index.html`을 선택해 Safari, Chrome 등 웹브라우저로 엽니다.
3. 온라인이면 HTML 파일 하나만으로 최신 자료를 불러와 실행합니다.

GitHub 화면에서 HTML 코드를 직접 열면 텍스트로 보일 수 있습니다. 반드시 파일을 먼저 다운로드한 뒤 웹브라우저로 여세요.

`index.html`에는 CSS와 앱 JavaScript가 내장되어 있어 다른 화면 파일이 없어도 레이아웃과 메뉴가 유지됩니다. 실행 직후 GitHub의 최신 검색 색인을 확인하고 제목·본문·첨부파일 텍스트를 브라우저 안에서 검색합니다. 인터넷 없이 사용하려면 저장소 ZIP의 `data/` 폴더를 `index.html`과 함께 보관해야 합니다.

RSS 메뉴는 실제 수집된 자료를 출처별로 바로 보여줍니다. OpenAPI 메뉴는 직접 연동 전까지 각 주제와 관련된 RSS·첨부자료 검색으로 연결되며, 연동 상태를 화면에 구분해 표시합니다.

## 자료 자동 갱신과 로컬 반영

GitHub Actions가 공식 RSS 16종을 매시간 17분에 확인하고, 첨부파일을 매일 03:30 KST에 다시 처리합니다. 자료가 바뀐 경우에만 `data/search-index.js`를 자동 커밋합니다.

온라인이면 HTML을 열 때마다 GitHub의 최신 검색 색인을 자동으로 가져옵니다. 원격 파일은 코드로 실행하지 않고 JSON 데이터로만 검증·파싱합니다. 인터넷이 없거나 30초 안에 최신본을 받지 못하면 ZIP에 포함된 내장 색인으로 자동 전환합니다.

내장 자료 자체도 새 버전으로 바꾸려면 다음 중 하나를 수행합니다.

- Git으로 받은 경우 `git pull`
- ZIP으로 받은 경우 GitHub에서 최신 ZIP을 다시 내려받아 압축 해제

첨부파일 추출 워커 테스트:

```bash
python3 -m pip install -r worker/requirements.txt
python3 -m unittest discover -s worker/tests -v
```

개별 파일 추출:

```bash
python3 -m worker.extract ./sample.pdf
python3 -m worker.extract ./sample.xlsx --text
```

RSS 수집:

```bash
python3 -m worker.collect_rss
```

화면 코드를 수정한 뒤 단일 HTML을 다시 생성하려면:

```bash
python3 tools/build_standalone_html.py
```

## 운영 방식

- 화면: CSS·JavaScript가 내장된 단일 `index.html`
- 검색 데이터: GitHub의 `data/search-index.js`
- 수집·문서 처리: GitHub Actions + Python 워커
- 검색 접근: 로그인 없는 로컬 실행
- Vercel·Supabase·Node.js: 사용하지 않음
- AI 질의응답: 검색 MVP 품질 검증 후 별도 단계에서 재검토



## 공공데이터 OpenAPI 연동

인천항만공사가 data.go.kr에 공개한 OpenAPI 46종을 `config/openapi-sources.json`으로 관리합니다. GitHub Actions는 `DATA_GO_KR_SERVICE_KEY` Secret을 통해 API를 호출하며, 인증키는 색인·로그·커밋에 저장하지 않습니다. 응답은 JSON/XML을 정규화하고 페이지네이션·재시도·체크섬 중복 제거를 적용합니다.
