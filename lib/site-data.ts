export const FEATURED_SOURCES = [
  { icon: "▤", type: "RSS · 16개 피드", title: "IPA 공식 홈페이지", description: "새소식, 보도자료, 항만통계와 공개자료" },
  { icon: "⌁", type: "OPEN API", title: "공공데이터포털", description: "물동량, 선석, 갑문과 실시간 운항정보" },
  { icon: "◫", type: "PUBLIC DOCUMENTS", title: "공개 문서·첨부파일", description: "출처와 게시일을 보존한 원문 기반 검색" },
] as const;

export const RECENT_ITEMS = [
  { category: "새소식", title: "RSS 최신 항목이 이곳에 표시됩니다", description: "공식 피드 수집기 연결 전의 예시 화면입니다.", date: "준비 중" },
  { category: "항만통계", title: "공공데이터 API 동기화 현황", description: "API별 갱신주기와 수집상태를 함께 제공합니다.", date: "준비 중" },
  { category: "보도자료", title: "원문 링크와 게시일을 보존합니다", description: "AI 답변에서도 근거가 된 원문을 바로 확인할 수 있습니다.", date: "준비 중" },
] as const;

export const AI_PROVIDERS = [
  { name: "ChatGPT", shortName: "O", className: "openai", description: "OpenAI 공식 API 인증 지원 범위 확인 중" },
  { name: "Gemini", shortName: "✦", className: "gemini", description: "Google AI 또는 Vertex AI 공식 인증 검토 중" },
  { name: "Claude", shortName: "A", className: "claude", description: "Anthropic 공식 API 인증 지원 범위 확인 중" },
] as const;

export const RSS_SOURCES = [
  { name: "COE 포토", category: "IPA 소개", boardKey: 381 },
  { name: "역대 사장", category: "IPA 소개", boardKey: 323 },
  { name: "역대 사장 활동", category: "IPA 소개", boardKey: 196 },
  { name: "정보공개 목록", category: "정보공개", boardKey: 137 },
  { name: "서식 자료실", category: "정보공개", boardKey: 234 },
  { name: "부서별 첨부자료", category: "정보공개", boardKey: 233 },
  { name: "제개정 예정 사규", category: "정보공개", boardKey: 231 },
  { name: "사회공헌 활동", category: "ESG 경영", boardKey: 193 },
  { name: "인권경영 자료", category: "ESG 경영", boardKey: 345 },
  { name: "윤리경영 포스터 및 표어", category: "ESG 경영", boardKey: 343 },
  { name: "반부패청렴자료", category: "ESG 경영", boardKey: 211 },
  { name: "새소식", category: "모두의 인천항", boardKey: 213 },
  { name: "항만 자료실", category: "모두의 인천항", boardKey: 328 },
  { name: "PRESS RELEASE", category: "모두의 인천항", boardKey: 217 },
  { name: "항만통계", category: "모두의 인천항", boardKey: 224 },
  { name: "자료집", category: "모두의 인천항", boardKey: 222 },
] as const;

