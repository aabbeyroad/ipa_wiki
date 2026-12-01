(function () {
  "use strict";

  const REMOTE_INDEX_URL = "https://raw.githubusercontent.com/aabbeyroad/ipa_wiki/main/data/search-index.js";
  const INDEX_PREFIX = "window.IPA_SEARCH_INDEX = ";
  let index = window.IPA_SEARCH_INDEX && Array.isArray(window.IPA_SEARCH_INDEX.items)
    ? window.IPA_SEARCH_INDEX
    : null;
  const elements = {
    form: document.querySelector("#search-form"),
    input: document.querySelector("#search-input"),
    status: document.querySelector("#data-status"),
    searchSection: document.querySelector("#search"),
    resultTitle: document.querySelector("#result-title"),
    resultCount: document.querySelector("#result-count"),
    results: document.querySelector("#search-results"),
    empty: document.querySelector("#empty-state"),
    filters: document.querySelector("#category-filter"),
    clear: document.querySelector("#clear-search"),
    recent: document.querySelector("#recent-list"),
    indexCount: document.querySelector("#index-count"),
    rssMenu: document.querySelector("#rss-source-menu"),
    openapiMenu: document.querySelector("#openapi-source-menu"),
    apiNotice: document.querySelector("#api-notice"),
  };

  let items = index ? index.items : [];
  let categories = getCategories(items);
  let activeCategory = "";
  let activeQuery = "";
  let activeSource = "";
  let activeSourceType = "";
  let openapiSources = index && Array.isArray(index.openapi_sources) ? index.openapi_sources : [];

  function getCategories(indexItems) {
    return [...new Set(indexItems.map((item) => item.category).filter(Boolean))]
      .sort((a, b) => a.localeCompare(b, "ko"));
  }

  function normalize(value) {
    return String(value || "").toLocaleLowerCase("ko-KR").replace(/\s+/g, " ").trim();
  }

  function formatDate(value) {
    return value ? String(value).slice(0, 10) : "날짜 없음";
  }

  function safeSourceUrl(value) {
    try {
      const url = new URL(value);
      if (url.protocol === "https:" && ["icpa.or.kr", "www.icpa.or.kr"].includes(url.hostname)) {
        return url.href;
      }
    } catch (_) {
      // Invalid or non-web URLs are not rendered as links.
    }
    return "https://www.icpa.or.kr";
  }

  function appendTextElement(parent, tag, className, text) {
    const element = document.createElement(tag);
    if (className) element.className = className;
    element.textContent = text;
    parent.appendChild(element);
    return element;
  }

  function createSnippet(item, terms) {
    const candidates = [item.body_text, item.attachment_text].filter(Boolean);
    const text = candidates.find((candidate) => {
      const normalized = normalize(candidate);
      return terms.some((term) => normalized.includes(term));
    }) || candidates[0] || "본문 미리보기가 없습니다.";
    const lower = normalize(text);
    const positions = terms.map((term) => lower.indexOf(term)).filter((position) => position >= 0);
    const first = positions.length ? Math.min(...positions) : 0;
    const start = Math.max(0, first - 70);
    const end = Math.min(text.length, start + 220);
    return `${start > 0 ? "…" : ""}${text.slice(start, end).trim()}${end < text.length ? "…" : ""}`;
  }

  function search(query, category, source) {
    const phrase = normalize(query);
    const terms = [...new Set(phrase.split(" ").filter(Boolean))];
    if ((!phrase || !terms.length) && !source) return [];

    return items
      .filter((item) => !category || item.category === category)
      .filter((item) => !source || item.source_name === source)
      .filter((item) => !activeSourceType || item.source_type === activeSourceType)
      .map((item) => {
        if (!phrase) {
          return { item, score: 1, snippet: createSnippet(item, []) };
        }
        const title = normalize(item.title);
        const body = normalize(item.body_text);
        const attachment = normalize(item.attachment_text);
        const metadata = normalize(`${item.source_name} ${item.category}`);
        let score = 0;
        if (title.includes(phrase)) score += 40;
        if (body.includes(phrase)) score += 12;
        if (attachment.includes(phrase)) score += 12;
        terms.forEach((term) => {
          if (title.includes(term)) score += 12;
          if (metadata.includes(term)) score += 5;
          if (body.includes(term)) score += 2;
          if (attachment.includes(term)) score += 2;
        });
        return { item, score, snippet: createSnippet(item, terms) };
      })
      .filter((result) => result.score > 0)
      .sort((left, right) => right.score - left.score ||
        String(right.item.published_at || "").localeCompare(String(left.item.published_at || "")));
  }

  function renderResult(result) {
    const item = result.item;
    const article = document.createElement("article");
    article.className = "search-result";

    const meta = document.createElement("div");
    meta.className = "result-meta";
    appendTextElement(meta, "span", "category", item.category || "기타");
    appendTextElement(meta, "span", "", item.source_name || "인천항만공사");
    appendTextElement(meta, "time", "", formatDate(item.published_at));
    article.appendChild(meta);

    const heading = document.createElement("h3");
    const link = document.createElement("a");
    link.href = safeSourceUrl(item.canonical_url);
    link.target = "_blank";
    link.rel = "noopener noreferrer";
    link.textContent = item.title;
    heading.appendChild(link);
    article.appendChild(heading);
    appendTextElement(article, "p", "snippet", result.snippet);

    const footer = document.createElement("div");
    footer.className = "result-footer";
    const sourceLink = document.createElement("a");
    sourceLink.href = safeSourceUrl(item.canonical_url);
    sourceLink.target = "_blank";
    sourceLink.rel = "noopener noreferrer";
    sourceLink.textContent = "공식 원문 보기";
    footer.appendChild(sourceLink);
    if (Array.isArray(item.attachments) && item.attachments.length) {
      appendTextElement(footer, "span", "", `첨부파일 ${item.attachments.length}개`);
    }
    article.appendChild(footer);
    return article;
  }

  function renderFilters() {
    elements.filters.replaceChildren();
    const availableCategories = activeSource
      ? getCategories(items.filter((item) => item.source_name === activeSource))
      : categories;
    ["", ...availableCategories].forEach((category) => {
      const button = document.createElement("button");
      button.type = "button";
      button.textContent = category || "전체";
      button.className = category === activeCategory ? "selected" : "";
      button.addEventListener("click", () => {
        activeCategory = category;
        renderSearch();
      });
      elements.filters.appendChild(button);
    });
  }

  function renderSearch() {
    const results = search(activeQuery, activeCategory, activeSource);
    elements.searchSection.hidden = false;
    elements.resultTitle.textContent = activeSource
      ? `${activeSourceType === "openapi" ? "OpenAPI" : "RSS"} · ${activeSource}`
      : `“${activeQuery}” 검색`;
    elements.resultCount.textContent = results.length > 20
      ? `${results.length}건 중 관련도 높은 20건을 표시합니다.`
      : `${results.length}개의 관련 공개자료를 찾았습니다.`;
    elements.results.replaceChildren(...results.slice(0, 20).map(renderResult));
    elements.empty.hidden = results.length !== 0;
    renderFilters();
    elements.searchSection.scrollIntoView({ behavior: "smooth", block: "start" });
  }

  function runQuery(query) {
    const trimmed = query.trim();
    if (!trimmed) {
      elements.input.focus();
      return;
    }
    activeQuery = trimmed;
    activeCategory = "";
    activeSource = "";
    activeSourceType = "";
    elements.input.value = trimmed;
    renderRssMenu();
    renderSearch();
  }

  function browseSource(source) {
    activeSource = source;
    activeSourceType = "rss";
    activeQuery = "";
    activeCategory = "";
    elements.input.value = "";
    renderRssMenu();
    renderSearch();
  }

  function renderRssMenu() {
    const sources = [...new Set(items.filter((item) => item.source_type !== "openapi").map((item) => item.source_name).filter(Boolean))]
      .map((sourceName) => {
        const sourceItems = items.filter((item) => item.source_name === sourceName);
        return {
          name: sourceName,
          category: sourceItems[0]?.category || "기타",
          count: sourceItems.length,
        };
      })
      .sort((left, right) => left.category.localeCompare(right.category, "ko") || left.name.localeCompare(right.name, "ko"));
    const groups = new Map();
    sources.forEach((source) => {
      if (!groups.has(source.category)) groups.set(source.category, []);
      groups.get(source.category).push(source);
    });

    const groupNodes = [...groups.entries()].map(([category, groupSources]) => {
      const group = document.createElement("section");
      group.className = "rss-group";
      appendTextElement(group, "h4", "", category);
      const buttons = document.createElement("div");
      buttons.className = "rss-button-grid";
      groupSources.forEach((source) => {
        const button = document.createElement("button");
        button.type = "button";
        button.className = source.name === activeSource ? "selected" : "";
        const label = document.createElement("strong");
        label.textContent = source.name;
        const count = document.createElement("span");
        count.textContent = `${source.count}건`;
        button.append(label, count);
        button.addEventListener("click", () => browseSource(source.name));
        buttons.appendChild(button);
      });
      group.appendChild(buttons);
      return group;
    });
    if (!groupNodes.length) {
      const loading = document.createElement("p");
      loading.className = "menu-loading";
      loading.textContent = "GitHub에서 최신 RSS 목록을 불러오는 중입니다.";
      groupNodes.push(loading);
    }
    elements.rssMenu.replaceChildren(...groupNodes);
  }


  function browseOpenApi(source) {
    activeSource = source.title;
    activeSourceType = "openapi";
    activeQuery = "";
    activeCategory = "";
    elements.input.value = "";
    renderRssMenu();
    renderOpenApiMenu();
    renderSearch();
  }

  function renderOpenApiMenu() {
    if (!elements.openapiMenu) return;
    const sources = openapiSources.length ? openapiSources : [...new Map(items.filter((item) => item.source_type === "openapi").map((item) => [item.api_id, { id: item.api_id, title: item.source_name, detail_url: item.canonical_url }])).values()];
    elements.openapiMenu.replaceChildren(...sources.map((source) => {
      const button = document.createElement("button");
      button.type = "button";
      button.className = activeSourceType === "openapi" && activeSource === source.title ? "selected" : "";
      const strong = document.createElement("strong");
      strong.textContent = source.title;
      const status = document.createElement("span");
      const connected = items.some((item) => item.source_type === "openapi" && item.source_name === source.title);
      status.textContent = connected ? "연동 중" : "연동 준비";
      status.className = connected ? "api-connected" : "api-planned";
      button.append(strong, status);
      button.addEventListener("click", () => browseOpenApi(source));
      return button;
    }));
  }

  function renderRecent() {
    const recent = [...items]
      .sort((a, b) => String(b.published_at || "").localeCompare(String(a.published_at || "")))
      .slice(0, 5);
    const nodes = recent.map((item) => {
      const article = document.createElement("article");
      article.className = "recent-item";
      appendTextElement(article, "span", "recent-category", item.category || "기타");
      const content = document.createElement("div");
      const title = document.createElement("h3");
      const link = document.createElement("a");
      link.href = safeSourceUrl(item.canonical_url);
      link.target = "_blank";
      link.rel = "noopener noreferrer";
      link.textContent = item.title;
      title.appendChild(link);
      content.appendChild(title);
      appendTextElement(content, "p", "", (item.body_text || "공식 원문에서 자세한 내용을 확인하세요.").slice(0, 120));
      article.appendChild(content);
      appendTextElement(article, "time", "", formatDate(item.published_at));
      return article;
    });
    elements.recent.replaceChildren(...nodes);
  }

  function setIndex(nextIndex) {
    index = nextIndex;
    items = nextIndex.items;
    categories = getCategories(items);
    openapiSources = Array.isArray(nextIndex.openapi_sources) ? nextIndex.openapi_sources : [];
    elements.input.disabled = false;
    elements.form.querySelector("button").disabled = false;
    elements.indexCount.textContent = `공개자료 ${index.item_count.toLocaleString("ko-KR")}건 색인`;
    renderRecent();
    renderRssMenu();
    renderOpenApiMenu();
    if (activeQuery) renderSearch();
    if (activeSource) renderSearch();
  }

  function parseRemoteIndex(source) {
    const payload = source.trim();
    if (!payload.startsWith(INDEX_PREFIX) || !payload.endsWith(";")) {
      throw new Error("알 수 없는 검색 색인 형식입니다.");
    }
    const parsed = JSON.parse(payload.slice(INDEX_PREFIX.length, -1));
    if (!parsed || !Array.isArray(parsed.items) || parsed.item_count !== parsed.items.length) {
      throw new Error("검색 색인의 항목 수가 올바르지 않습니다.");
    }
    return parsed;
  }

  async function refreshFromGitHub() {
    const controller = new AbortController();
    const timeout = window.setTimeout(() => controller.abort(), 30000);
    try {
      const response = await fetch(`${REMOTE_INDEX_URL}?v=${Date.now()}`, {
        cache: "no-store",
        mode: "cors",
        signal: controller.signal,
      });
      if (!response.ok) throw new Error(`GitHub 응답 오류: ${response.status}`);
      const latest = parseRemoteIndex(await response.text());
      setIndex(latest);
      elements.status.classList.remove("offline", "error");
      elements.status.classList.add("online");
      elements.status.textContent = `온라인 최신 자료 · 공개자료 ${index.item_count.toLocaleString("ko-KR")}건 · 최신 게시일 ${formatDate(index.latest_published_at)}`;
    } catch (error) {
      elements.status.classList.remove("online", "error");
      if (index) {
        elements.status.classList.add("offline");
        elements.status.textContent = `내장 자료 사용 중 · 공개자료 ${index.item_count.toLocaleString("ko-KR")}건 · 최신 게시일 ${formatDate(index.latest_published_at)}`;
        console.info("GitHub 최신 색인을 불러오지 못해 내장 자료를 사용합니다.", error);
      } else {
        elements.status.classList.add("error");
        elements.status.textContent = "최신 자료를 불러오지 못했습니다. 인터넷 연결을 확인한 뒤 HTML을 다시 열어 주세요.";
        console.info("로컬 또는 GitHub 검색 색인을 불러오지 못했습니다.", error);
      }
    } finally {
      window.clearTimeout(timeout);
    }
  }

  elements.form.addEventListener("submit", (event) => {
    event.preventDefault();
    runQuery(elements.input.value);
  });
  document.querySelectorAll("[data-query]").forEach((button) => {
    button.addEventListener("click", () => runQuery(button.dataset.query || ""));
  });
  document.querySelectorAll("[data-api-query]").forEach((button) => {
    button.addEventListener("click", () => {
      const query = button.dataset.apiQuery || "";
      elements.apiNotice.textContent = `“${button.querySelector("strong").textContent}” OpenAPI 직접 연동 전입니다. 현재 RSS·첨부자료에서 관련 내용을 검색합니다.`;
      runQuery(query);
    });
  });
  elements.clear.addEventListener("click", () => {
    elements.searchSection.hidden = true;
    activeQuery = "";
    activeCategory = "";
    activeSource = "";
    activeSourceType = "";
    elements.input.value = "";
    renderRssMenu();
    renderOpenApiMenu();
    window.scrollTo({ top: 0, behavior: "smooth" });
  });

  if (index) {
    elements.status.textContent = `내장 자료 준비 완료 · GitHub 최신 자료 확인 중 · 공개자료 ${index.item_count.toLocaleString("ko-KR")}건`;
    elements.indexCount.textContent = `공개자료 ${index.item_count.toLocaleString("ko-KR")}건 색인`;
    renderRecent();
  } else {
    elements.status.textContent = "단일 HTML 모드 · GitHub 최신 자료를 불러오는 중입니다.";
    elements.indexCount.textContent = "최신 공개자료 확인 중";
    elements.input.disabled = true;
    elements.form.querySelector("button").disabled = true;
  }
  renderRssMenu();
  renderOpenApiMenu();
  refreshFromGitHub();
})();
