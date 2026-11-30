import Link from "next/link";
import { getCategories, searchDocuments } from "@/lib/search";

type SearchPageProps = { searchParams: Promise<{ q?: string; category?: string }> };

export default async function SearchPage({ searchParams }: SearchPageProps) {
  const { q = "", category = "" } = await searchParams;
  const results = searchDocuments(q, category || undefined);
  const categories = getCategories();

  return (
    <main className="search-page">
      <Link className="brand" href="/">
        <span className="brand-mark">IPA</span><span>WIKI</span>
      </Link>
      <section className="search-panel">
        <span className="section-kicker">PUBLIC DATA SEARCH</span>
        <h1>{q ? `“${q}” 검색` : "공개자료 검색"}</h1>
        <form className="search-box" action="/search" method="get">
          <label className="sr-only" htmlFor="search-q">검색어</label>
          <input id="search-q" name="q" defaultValue={q} placeholder="검색어를 입력하세요" autoFocus />
          <button type="submit">검색</button>
        </form>
        {q && (
          <>
            <div className="category-filter" aria-label="자료 분류 필터">
              <Link className={!category ? "selected" : ""} href={`/search?q=${encodeURIComponent(q)}`}>전체</Link>
              {categories.map((value) => (
                <Link
                  className={category === value ? "selected" : ""}
                  href={`/search?q=${encodeURIComponent(q)}&category=${encodeURIComponent(value)}`}
                  key={value}
                >{value}</Link>
              ))}
            </div>
            <p className="result-count"><strong>{results.length}</strong>개의 관련 공개자료를 찾았습니다.</p>
            <div className="search-results">
              {results.map((result) => (
                <article className="search-result" key={result.canonical_url}>
                  <div className="result-meta">
                    <span>{result.category}</span>
                    <span>{result.source_name}</span>
                    {result.published_at && <time>{result.published_at.slice(0, 10)}</time>}
                  </div>
                  <h2><a href={result.canonical_url}>{result.title}</a></h2>
                  <p>{result.snippet}</p>
                  <div className="result-footer">
                    <a href={result.canonical_url}>공식 원문 보기 ↗</a>
                    {result.attachments.length > 0 && <span>첨부파일 {result.attachments.length}개</span>}
                  </div>
                </article>
              ))}
            </div>
            {results.length === 0 && (
              <div className="empty-state">
                <strong>일치하는 공개자료가 없습니다.</strong>
                <p>검색어를 줄이거나 다른 표현으로 다시 검색해 보세요.</p>
              </div>
            )}
          </>
        )}
        {!q && <div className="empty-state"><strong>검색어를 입력해 주세요.</strong><p>제목, 본문, 분류와 첨부파일 텍스트를 검색합니다.</p></div>}
      </section>
    </main>
  );
}

