import searchIndex from "@/data/search-index.json";

export type SearchItem = {
  source_name: string;
  category: string;
  board_key: number;
  title: string;
  canonical_url: string;
  published_at: string | null;
  body_text: string;
  attachments: Array<{ file_name?: string; url?: string; status?: string }>;
  attachment_text: string;
};

export type SearchResult = SearchItem & { score: number; snippet: string };

const items = searchIndex.items as SearchItem[];

function normalized(value: string) {
  return value.toLocaleLowerCase("ko-KR").replace(/\s+/g, " ").trim();
}

function createSnippet(item: SearchItem, terms: string[]) {
  const candidates = [item.body_text, item.attachment_text].filter(Boolean);
  const text = candidates.find((candidate) => {
    const value = normalized(candidate);
    return terms.some((term) => value.includes(term));
  }) || candidates[0] || "본문 미리보기가 없습니다.";
  const lower = normalized(text);
  const positions = terms.map((term) => lower.indexOf(term)).filter((position) => position >= 0);
  const first = positions.length ? Math.min(...positions) : 0;
  const start = Math.max(0, first - 70);
  const end = Math.min(text.length, start + 220);
  return `${start > 0 ? "…" : ""}${text.slice(start, end).trim()}${end < text.length ? "…" : ""}`;
}

export function searchDocuments(query: string, category?: string, limit = 20): SearchResult[] {
  const phrase = normalized(query);
  const terms = [...new Set(phrase.split(" ").filter((term) => term.length >= 2))];
  if (!phrase || !terms.length) return [];

  return items
    .filter((item) => !category || item.category === category)
    .map((item) => {
      const title = normalized(item.title);
      const body = normalized(item.body_text);
      const attachment = normalized(item.attachment_text);
      const metadata = normalized(`${item.source_name} ${item.category}`);
      let score = 0;
      if (title.includes(phrase)) score += 40;
      if (body.includes(phrase)) score += 12;
      if (attachment.includes(phrase)) score += 12;
      for (const term of terms) {
        if (title.includes(term)) score += 12;
        if (metadata.includes(term)) score += 5;
        if (body.includes(term)) score += 2;
        if (attachment.includes(term)) score += 2;
      }
      return { ...item, score, snippet: createSnippet(item, terms) };
    })
    .filter((item) => item.score > 0)
    .sort((left, right) => right.score - left.score || (right.published_at || "").localeCompare(left.published_at || ""))
    .slice(0, limit);
}

export function getCategories() {
  return [...new Set(items.map((item) => item.category))].sort((a, b) => a.localeCompare(b, "ko"));
}

export function getRecentDocuments(limit = 3) {
  return [...items]
    .sort((left, right) => (right.published_at || "").localeCompare(left.published_at || ""))
    .slice(0, limit);
}

export const indexMetadata = {
  itemCount: searchIndex.item_count,
  latestPublishedAt: searchIndex.latest_published_at,
};

