# 데이터 소스

## IPA 공식 RSS

기본 형식은 `https://www.icpa.or.kr/article/rssFeed.do?boardKey={boardKey}`입니다.

| 분류 | 피드 | boardKey |
|---|---|---:|
| IPA 소개 | COE 포토 | 381 |
| IPA 소개 | 역대 사장 | 323 |
| IPA 소개 | 역대 사장 활동 | 196 |
| 정보공개 | 정보공개 목록 | 137 |
| 정보공개 | 서식 자료실 | 234 |
| 정보공개 | 부서별 첨부자료 | 233 |
| 정보공개 | 제개정 예정 사규 | 231 |
| ESG 경영 | 사회공헌 활동 | 193 |
| ESG 경영 | 인권경영 자료 | 345 |
| ESG 경영 | 윤리경영 포스터 및 표어 | 343 |
| ESG 경영 | 반부패청렴자료 | 211 |
| 모두의 인천항 | 새소식 | 213 |
| 모두의 인천항 | 항만 자료실 | 328 |
| 모두의 인천항 | PRESS RELEASE | 217 |
| 모두의 인천항 | 항만통계 | 224 |
| 모두의 인천항 | 자료집 | 222 |

### 수집 주의사항

- HTTP 헤더와 XML 선언의 문자셋이 다를 수 있어 EUC-KR 우선 감지와 UTF-8 정규화가 필요합니다.
- RSS 항목 링크가 `http`로 제공되더라도 저장 시 공식 `https` 주소로 검증합니다.
- 본문 HTML은 정제하되 원문 URL과 게시일을 보존합니다.

## 공공데이터포털

인천항만공사 OpenAPI 46종은 `config/openapi-sources.json`에서 data.go.kr 상세 페이지와 엔드포인트를 관리합니다.

수집기는 모든 항목에 `source_type: openapi`를 부여하고, `DATA_GO_KR_SERVICE_KEY`는 GitHub Actions Secret에서만 읽습니다.

우선 검토 대상:

- 인천항 물동량 처리 실적
- 선석 이용 정보
- 터미널 혼잡도
- 여객터미널 실시간 운항정보
- 선박 제원 및 AIS 정보
- 항만운영 통계
- 갑문, 수위, 풍향·풍속 정보
- 예·도선 통합 정보
- 공개 홈페이지 보도자료 및 메뉴정보 파일데이터

대부분 REST/XML이며 공공데이터포털 서비스 키가 필요합니다. 서비스별 자동승인 여부, 호출 한도, 갱신주기, 이용허락범위를 메타데이터와 함께 저장합니다.

## 홈페이지

- `https://www.icpa.or.kr/sitemap.xml`: 초기 공개 페이지 후보 발견용
- `https://www.icpa.or.kr/robots.txt`: `/search/` 수집 제한 확인
- 사이트맵의 `lastmod`는 최신성 판단의 단독 근거로 사용하지 않습니다.
- RSS/API에 없는 공개 콘텐츠만 낮은 빈도로 수집합니다.

## 공통 메타데이터

각 문서에는 다음 필드를 저장합니다.

- `source_id`, `source_type`, `canonical_url`
- `title`, `body_text`, `published_at`, `fetched_at`
- `department`, `category`, `board_key`
- `license`, `checksum`, `language`
- `attachment_urls`, `content_updated_at`

## 첨부파일 추출

| 형식 | 기본 처리 | 보조 처리 |
|---|---|---|
| PDF | PyMuPDF 페이지별 텍스트 추출 | 텍스트가 없는 페이지만 한국어·영어 OCR |
| HWP | `hwp5txt` 전체 본문 변환 | OLE `PrvText` 미리보기 스트림 |
| HWPX | ZIP 내부 `Contents/section*.xml` 직접 파싱 | 섹션별 추출 실패 기록 |
| XLS | `xlrd`로 시트·행 추출 | 원본 시트 이름 보존 |
| XLSX/XLSM | `openpyxl` 읽기 전용 추출 | 수식은 저장된 계산값 우선 |

암호화, 손상, 제한시간 초과 파일은 게시글 수집을 중단시키지 않고 첨부파일 단위로 `failed` 또는 `encrypted` 상태를 기록합니다.

