import Link from "next/link";
import { AI_PROVIDERS, FEATURED_SOURCES, RECENT_ITEMS } from "@/lib/site-data";

export default function Home() {
  return (
    <main>
      <header className="site-header">
        <Link className="brand" href="/" aria-label="IPA WIKI 홈">
          <span className="brand-mark">IPA</span>
          <span>WIKI</span>
        </Link>
        <nav aria-label="주 메뉴">
          <a href="#sources">데이터 출처</a>
          <a href="#ai-connect">AI 연결</a>
          <a href="https://github.com/aabbeyroad/ipa_wiki">GitHub</a>
        </nav>
      </header>

      <section className="hero">
        <div className="eyebrow">INCHEON PORT PUBLIC KNOWLEDGE</div>
        <h1>
          인천항의 정보를
          <br />한 곳에서 찾으세요.
        </h1>
        <p className="hero-copy">
          공지, 보도자료, 항만통계와 공공데이터를 검색하고<br className="desktop-break" />
          원문 근거가 표시된 답변을 확인합니다.
        </p>

        <form className="search-box" action="/search" method="get">
          <label className="sr-only" htmlFor="q">인천항 정보 검색</label>
          <span aria-hidden="true" className="search-icon">⌕</span>
          <input id="q" name="q" placeholder="예: 2026년 인천항 컨테이너 물동량은?" />
          <button type="submit">검색</button>
        </form>

        <div className="quick-queries" aria-label="추천 검색어">
          <span>추천</span>
          <Link href="/search?q=항만통계">항만통계</Link>
          <Link href="/search?q=여객터미널+운항정보">여객터미널 운항정보</Link>
          <Link href="/search?q=인천항+갑문">인천항 갑문</Link>
        </div>
      </section>

      <section className="content-section" id="sources">
        <div className="section-heading">
          <div>
            <span className="section-kicker">TRUSTED SOURCES</span>
            <h2>공식 공개자료를 우선합니다</h2>
          </div>
          <Link className="text-link" href="/api/sources">전체 소스 보기 →</Link>
        </div>

        <div className="source-grid">
          {FEATURED_SOURCES.map((source) => (
            <article className="source-card" key={source.title}>
              <div className="source-icon" aria-hidden="true">{source.icon}</div>
              <div>
                <span className="source-type">{source.type}</span>
                <h3>{source.title}</h3>
                <p>{source.description}</p>
              </div>
            </article>
          ))}
        </div>
      </section>

      <section className="content-section recent-section">
        <div className="section-heading">
          <div>
            <span className="section-kicker">RECENT UPDATES</span>
            <h2>최근 공개정보</h2>
          </div>
          <span className="status-pill"><i /> 수집기 연결 예정</span>
        </div>

        <div className="recent-list">
          {RECENT_ITEMS.map((item) => (
            <article className="recent-item" key={item.title}>
              <span className="recent-category">{item.category}</span>
              <div>
                <h3>{item.title}</h3>
                <p>{item.description}</p>
              </div>
              <time>{item.date}</time>
            </article>
          ))}
        </div>
      </section>

      <section className="ai-section" id="ai-connect">
        <div className="ai-intro">
          <span className="section-kicker light">OPTIONAL AI CONNECTION</span>
          <h2>원하는 AI를<br />선택해서 연결하세요.</h2>
          <p>검색은 로그인 없이 이용할 수 있습니다. AI 연결 시 질문과 검색 근거가 선택한 제공자에게 전송됩니다.</p>
        </div>

        <div className="provider-list">
          {AI_PROVIDERS.map((provider) => (
            <article className="provider-card" key={provider.name}>
              <div className={`provider-logo ${provider.className}`}>{provider.shortName}</div>
              <div className="provider-copy">
                <h3>{provider.name}</h3>
                <p>{provider.description}</p>
              </div>
              <button disabled title="공식 API 인증 방식 확정 후 활성화">연결 준비 중</button>
            </article>
          ))}
          <p className="provider-note">소비자 구독과 API 사용 권한은 다를 수 있습니다. 공식 인증 방식만 지원합니다.</p>
        </div>
      </section>

      <footer>
        <div className="brand footer-brand"><span className="brand-mark">IPA</span><span>WIKI</span></div>
        <p>인천항만공사 공개자료를 더 쉽게 찾기 위한 오픈소스 프로젝트</p>
        <a href="https://www.icpa.or.kr">원문 사이트 ↗</a>
      </footer>
    </main>
  );
}

