# IPA WIKI

인천항과 인천항만공사의 공개 정보를 빠르게 검색하고 원문 출처를 확인할 수 있는 웹 애플리케이션입니다.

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

Next.js 기반 초기 화면과 공개 RSS 소스 API, Supabase 검색 스키마를 구현했습니다.

## 로컬 실행

```bash
npm install
npm run dev
```

브라우저에서 `http://localhost:3000`을 엽니다. Supabase 연결 전에도 초기 화면과 `/api/health`, `/api/sources`를 확인할 수 있습니다.

첨부파일 추출 워커 테스트:

```bash
python3 -m pip install -r worker/requirements.txt
npm run test:worker
```

개별 파일 추출:

```bash
python3 -m worker.extract ./sample.pdf
python3 -m worker.extract ./sample.xlsx --text
```

RSS 수집:

```bash
npm run collect:rss
```

자동 수집 일정은 RSS 매시간 17분, 첨부파일 재처리 매일 03:30 KST입니다. Supabase 연결 전에는 RSS 결과가 GitHub Actions 단기 아티팩트로만 보관됩니다.

## 배포 방향

- 웹/API: Vercel
- 데이터베이스·벡터 검색: Supabase Postgres + pgvector
- 검색 접근: 로그인 없는 공개 서비스
- AI 질의응답: 검색 MVP 품질 검증 후 별도 단계에서 재검토

