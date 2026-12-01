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
4. 분류·날짜·출처 필터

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

1. 저장소의 ZIP 파일을 내려받아 압축을 풉니다.
2. 루트의 `index.html`을 더블클릭합니다.
3. 별도 설치, 로그인, 데이터베이스, 로컬 서버 없이 바로 검색합니다.

`index.html`, `assets/`, `data/` 폴더는 같은 위치에 있어야 합니다. HTML은 `data/search-index.js`에 포함된 제목·본문·첨부파일 텍스트를 브라우저 안에서 검색합니다.

## 자료 자동 갱신과 로컬 반영

GitHub Actions가 공식 RSS 16종을 매시간 17분에 확인하고, 첨부파일을 매일 03:30 KST에 다시 처리합니다. 자료가 바뀐 경우에만 `data/search-index.js`를 자동 커밋합니다.

이미 내려받은 로컬 파일은 브라우저가 자동으로 덮어쓸 수 없습니다. 최신 자료를 보려면 다음 중 하나를 수행합니다.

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

## 운영 방식

- 화면: `index.html` + 순수 CSS/JavaScript
- 검색 데이터: GitHub의 `data/search-index.js`
- 수집·문서 처리: GitHub Actions + Python 워커
- 검색 접근: 로그인 없는 로컬 실행
- Vercel·Supabase·Node.js: 사용하지 않음
- AI 질의응답: 검색 MVP 품질 검증 후 별도 단계에서 재검토

