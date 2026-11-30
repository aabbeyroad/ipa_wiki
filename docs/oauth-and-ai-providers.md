# OAuth 및 AI 연결 정책

> 이 문서는 후속 검토 자료입니다. 2026-11-30 결정에 따라 AI 연결은 공개자료 검색 MVP 범위에서 제외되었습니다.

## 두 종류의 인증을 분리한다

1. **IPA WIKI 로그인**: 사용자가 누구인지 확인하는 인증입니다. 향후 IPA SSO, Microsoft Entra ID 또는 Google OIDC를 검토합니다.
2. **AI 제공자 연결**: 사용자의 권한으로 모델 API를 호출하기 위한 별도의 승인입니다.

로그인했다고 AI 제공자 사용 권한이 자동으로 생기지 않습니다.

## 제품 원칙

- AI 연결은 선택 사항이며 일반 검색은 연결 없이 동작합니다.
- Authorization Code + PKCE와 `state` 검증을 사용합니다.
- 토큰은 브라우저 저장소에 두지 않고 서버에서 암호화해 저장합니다.
- 필요한 최소 scope만 요청하고 연결 해제 시 토큰을 폐기합니다.
- 프롬프트에 포함되는 문서와 질문이 어느 제공자로 전송되는지 사전에 표시합니다.
- 토큰, API 키, 원문 전체를 로그에 남기지 않습니다.

## 제공자 호환성 원칙

일반적인 소비자용 ChatGPT·Claude·Gemini 구독은 제3자 웹앱의 API 사용 권한과 동일하지 않습니다. 제공자의 공식 OAuth가 모델 API 호출을 허용하는 경우에만 계정 연결을 제공합니다.

지원 형태는 다음 순서로 결정합니다.

1. 공식 사용자 OAuth로 모델 API 호출
2. 사용자의 클라우드 프로젝트를 연결하는 공식 OAuth
3. 사용자 API 키 등록(BYOK)
4. 기관이 제공하는 공용 모델

비공식 토큰 추출, 세션 쿠키 재사용, 소비자 구독 우회는 구현하지 않습니다.

## 연결 데이터 모델 초안

```text
User
  id
  login_provider
  subject

AIConnection
  user_id
  provider
  auth_method       # oauth | api_key | organization
  encrypted_secret
  granted_scopes
  expires_at
  status
```

## 연결 해제

- 저장된 access/refresh token 또는 API 키를 즉시 삭제합니다.
- 제공자가 revoke endpoint를 지원하면 함께 호출합니다.
- 기존 대화와 검색 기록의 보존 정책은 별도로 고지합니다.

