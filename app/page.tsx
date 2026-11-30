import Link from "next/link";
import { FEATURED_SOURCES, MVP_STEPS } from "@/lib/site-data";
import { getRecentDocuments, indexMetadata } from "@/lib/search";

export default function Home() {
  const recentItems = getRecentDocuments();
  return (
    <main>
      <header className="site-header">
        <Link className="brand" href="/" aria-label="IPA WIKI 홈">
          <span className="brand-mark">IPA</span>
          <span>WIKI</span>
        </Link>
        <nav aria-label="주 메뉴">
          <a href="#sources">데이터 출처</a>
          <a href="#roadmap">개발 현황</a>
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
          <span className="status-pill"><i /> 공개자료 {indexMetadata.itemCount}건 색인</span>
        </div>

        <div className="recent-list">
          {recentItems.map((item) => (
            <article className="recent-item" key={item.canonical_url}>
              <span className="recent-category">{item.category}</span>
              <div>
                <h3><a href={item.canonical_url}>{item.title}</a></h3>
                <p>{item.body_text.slice(0, 100) || "공식 원문에서 자세한 내용을 확인하세요."}</p>
              </div>
              <time>{item.published_at?.slice(0, 10) || "날짜 없음"}</time>
            </article>
          ))}
        </div>
      </section>

      <section className="focus-section" id="roadmap">
        <div className="focus-intro">
          <span className="section-kicker light">PUBLIC SEARCH FIRST</span>
          <h2>지금은 검색의<br />정확도를 만듭니다.</h2>
          <p>로그인 없이 공식 공개자료를 찾고, 게시일과 원문을 바로 확인하는 검색 MVP를 먼저 완성합니다.</p>
        </div>

        <div className="progress-list">
          {MVP_STEPS.map((step) => (
            <article className="progress-card" key={step.number}>
              <div className="step-number">{step.number}</div>
              <div className="progress-copy">
                <h3>{step.title}</h3>
                <p>{step.description}</p>
              </div>
              <span className={`step-status ${step.statusClass}`}>{step.status}</span>
            </article>
          ))}
          <p className="progress-note">AI 질의응답은 검색 품질 검증 후 별도 단계에서 검토합니다.</p>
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

