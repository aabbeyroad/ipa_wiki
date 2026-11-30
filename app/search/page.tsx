import Link from "next/link";

type SearchPageProps = { searchParams: Promise<{ q?: string }> };

export default async function SearchPage({ searchParams }: SearchPageProps) {
  const { q = "" } = await searchParams;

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
        <div className="empty-state">
          <strong>검색 색인을 준비하고 있습니다.</strong>
          <p>다음 단계에서 RSS 수집기와 Supabase 검색을 연결합니다.</p>
          <Link href="/">홈으로 돌아가기</Link>
        </div>
      </section>
    </main>
  );
}

