import fs from "node:fs";
import vm from "node:vm";


function createElement() {
  return {
    children: [],
    className: "",
    dataset: {},
    disabled: false,
    hidden: false,
    textContent: "",
    value: "",
    classList: { add() {}, remove() {} },
    addEventListener() {},
    append(...children) { this.children.push(...children); },
    appendChild(child) { this.children.push(child); return child; },
    focus() {},
    querySelector() { return null; },
    replaceChildren(...children) { this.children = children; },
    scrollIntoView() {},
  };
}

const elements = new Map();
[
  "#search-form", "#search-input", "#data-status", "#search", "#result-title",
  "#result-count", "#search-results", "#empty-state", "#category-filter",
  "#clear-search", "#recent-list", "#index-count", "#rss-source-menu", "#api-notice",
].forEach((selector) => elements.set(selector, createElement()));
const searchButton = createElement();
elements.get("#search-form").querySelector = () => searchButton;

const remoteIndex = {
  item_count: 1,
  latest_published_at: "2026-12-01T00:00:00+00:00",
  items: [{
    source_name: "새소식",
    category: "모두의 인천항",
    title: "인천항 테스트",
    canonical_url: "https://www.icpa.or.kr/test",
    published_at: "2026-12-01T00:00:00+00:00",
    body_text: "테스트 본문",
    attachment_text: "",
    attachments: [],
  }],
};

const document = {
  createElement,
  querySelector(selector) { return elements.get(selector) || null; },
  querySelectorAll() { return []; },
};
const window = {
  clearTimeout,
  IPA_SEARCH_INDEX: undefined,
  scrollTo() {},
  setTimeout,
};
const source = fs.readFileSync(new URL("../assets/app.js", import.meta.url), "utf8");
const payload = `window.IPA_SEARCH_INDEX = ${JSON.stringify(remoteIndex)};`;
const context = {
  AbortController,
  console,
  document,
  fetch: async () => ({ ok: true, status: 200, text: async () => payload }),
  Map,
  Set,
  URL,
  window,
};

vm.runInNewContext(source, context, { filename: "assets/app.js" });
await new Promise((resolve) => setTimeout(resolve, 20));

if (!elements.get("#data-status").textContent.startsWith("온라인 최신 자료")) {
  throw new Error("Online-only mode did not load the remote index.");
}
if (elements.get("#search-input").disabled || searchButton.disabled) {
  throw new Error("Search controls were not enabled after the remote index loaded.");
}
if (!elements.get("#index-count").textContent.includes("1건")) {
  throw new Error("Remote index count was not rendered.");
}
console.log("Online-only standalone app mode: ok");
