"use strict";

const search = document.querySelector("input[type=search]");
const mobile = matchMedia("(max-width: 48rem)");
if (search) {
  search.parentElement.hidden = false;
  document.addEventListener("keydown", event => {
    if (event.key !== "/" || event.ctrlKey || event.metaKey || event.altKey ||
        event.target === search) return;
    event.preventDefault();
    const details = search.closest("details");
    if (details) details.open = true;
    search.focus();
  });
}

function matches(text) {
  const haystack = text.toLowerCase().replace(/[$/]raca-/g, "raca-");
  const terms = search.value.toLowerCase().trim().replace(/[$/]raca-/g, "raca-");
  return terms.split(/\s+/).every(word => haystack.includes(word));
}

function switchButtons(selector, apply, preference) {
  const buttons = [...document.querySelectorAll(selector)];
  if (!buttons.length) return;
  function select(active) {
    for (const button of buttons) button.setAttribute("aria-pressed", String(button === active));
    apply(active);
  }
  let chosen;
  try { if (preference) chosen = localStorage.getItem(preference); } catch {}
  select(buttons[Number(chosen)] || buttons[0]);
  buttons.forEach((button, i) => button.addEventListener("click", () => {
    select(button);
    try { if (preference) localStorage.setItem(preference, i); } catch {}
  }));
  buttons[0].parentElement.hidden = false;
}

const catalog = document.querySelector(".catalog");
if (catalog) {
  const cards = [...catalog.querySelectorAll(".card")];
  const index = cards.map(card => ({
    title: card.textContent,
    intro: card.dataset.intro,
    examples: JSON.parse(card.dataset.search || "[]"),
    link: card.querySelector("a"),
  }));
  const filters = [...catalog.querySelectorAll("[data-filter]")];
  const params = new URLSearchParams(location.search);
  search.value = params.get("q") || "";
  let category = filters.find(b => b.dataset.filter === params.get("category")) || filters[0];

  function filter() {
    for (const button of filters) button.setAttribute("aria-pressed", String(category === button));
    const value = category.dataset.filter;
    let total = 0;
    cards.forEach((card, i) => {
      const {title, intro, examples, link} = index[i];
      const direct = matches(title);
      const match = direct ? -1 : examples.findIndex(text => matches(title + " " + text));
      card.hidden = (value && card.dataset.category !== value) ||
        (!direct && match < 0 && !matches(title + " " + intro));
      link.hash = match < 0 ? "" : "example-" + (match + 1);
      if (!card.hidden) total++;
    });
    const noun = catalog.dataset.noun || "skill";
    catalog.querySelector("[role=status]").textContent = total + " " + noun + (total === 1 ? "" : "s");
    catalog.querySelector(".empty").hidden = total !== 0;
    const url = new URL(location.href);
    for (const [key, term] of [["q", search.value], ["category", value]]) {
      if (term) url.searchParams.set(key, term);
      else url.searchParams.delete(key);
    }
    history.replaceState(null, "", url);
  }
  filters.forEach(button => button.addEventListener("click", () => {
    category = button;
    filter();
  }));
  search.addEventListener("input", filter);
  catalog.querySelector("[data-clear]").addEventListener("click", () => {
    search.value = "";
    category = filters[0];
    filter();
    search.focus();
  });
  switchButtons("[data-view]", button => {
    catalog.querySelector(".cards").classList.toggle("rows", button.dataset.view === "list");
  }, "raca:view");
  catalog.querySelector(".toolbar").hidden = false;
  filter();
}

const reader = document.querySelector(".reader");
if (reader) {
  const picker = reader.querySelector("aside details");
  const list = picker.querySelector("nav");
  const links = [...list.querySelectorAll("a")];
  const panels = [...reader.querySelectorAll(".example")];
  const index = panels.map((panel, i) => [
    links[i].parentElement.querySelector("strong").textContent,
    ...Array.from(panel.querySelectorAll("h2, code, .reply, .notes p"), el => el.textContent),
  ].join(" "));
  const pager = reader.querySelector(".pager");
  const prev = pager.querySelector("[data-prev]");
  const next = pager.querySelector("[data-next]");
  function updatePager() {
    const i = fromHash();
    const before = links.slice(0, i).reverse().find(link => !link.hidden);
    const after = links.slice(i + 1).find(link => !link.hidden);
    pager.hidden = !before && !after;
    prev.disabled = !before;
    next.disabled = !after;
    prev.onclick = () => before?.click();
    next.onclick = () => after?.click();
  }
  const fromHash = () => Math.max(0, links.findIndex(link => link.hash === location.hash));
  const current = picker.querySelector("[role=status]");
  const resize = () => { picker.open = !mobile.matches; };
  mobile.addEventListener("change", resize);
  resize();

  function show(i, navigate = false) {
    panels.forEach((panel, j) => {
      panel.hidden = j !== i;
      if (j === i) links[j].setAttribute("aria-current", "location");
      else links[j].removeAttribute("aria-current");
    });
    updatePager();
    if (navigate && mobile.matches) picker.open = false;
    const active = links[i];
    if (picker.open && !active.hidden) {
      const top = active.offsetTop;
      if (top < list.scrollTop || top + active.offsetHeight > list.scrollTop + list.clientHeight) {
        list.scrollTop = top - list.clientHeight / 3;
      }
    }
    if (navigate) {
      panels[i].focus({preventScroll: true});
      if (reader.getBoundingClientRect().top < document.querySelector("header").offsetHeight || mobile.matches) reader.scrollIntoView();
    }
  }
  function filter() {
    let total = 0;
    links.forEach((link, i) => {
      link.hidden = !matches(index[i]);
      if (!link.hidden) total++;
    });
    for (const topic of list.children) topic.hidden = !topic.querySelector("a:not([hidden])");
    updatePager();
    current.textContent = total;
    picker.querySelector(".empty").hidden = total !== 0;
  }
  search.addEventListener("input", filter);
  search.addEventListener("keydown", event => {
    if (event.key === "Enter") links.find(link => !link.hidden)?.click();
  });
  picker.querySelector("[data-clear]").addEventListener("click", () => {
    search.value = "";
    filter();
    search.focus();
  });
  links.forEach((link, i) => link.addEventListener("click", event => {
    if (event.ctrlKey || event.metaKey || event.shiftKey || event.altKey) return;
    event.preventDefault();
    if (location.hash !== link.hash) history.pushState(null, "", link.hash);
    show(i, true);
  }));
  window.addEventListener("hashchange", () => {
    search.value = "";
    filter();
    show(fromHash(), true);
  });
  reader.classList.add("ready");
  show(fromHash());
  if (location.hash && panels.some(p => "#" + p.id === location.hash)) {
    window.addEventListener("load", () => reader.scrollIntoView(), {once: true});
  }
}

for (const button of document.querySelectorAll("[data-copy], [data-link]")) {
  const code = button.closest(".command")?.querySelector("code");
  const label = button.querySelector("span");
  const original = label.textContent;
  let timer;
  button.hidden = false;
  button.addEventListener("click", async () => {
    clearTimeout(timer);
    const url = new URL(location.href);
    if (!code) {
      const article = button.closest("article");
      url.hash = article.id;
      url.searchParams.set("agent", article.dataset.preview);
    }
    const text = code ? code.textContent : url.href;
    try {
      await navigator.clipboard.writeText(text);
      label.textContent = "Copied";
    } catch {
      if (code) {
        const range = document.createRange();
        range.selectNodeContents(code);
        window.getSelection().removeAllRanges();
        window.getSelection().addRange(range);
        label.textContent = "Text selected";
      } else {
        window.prompt("Copy this link", text);
      }
    }
    timer = setTimeout(() => { label.textContent = original; }, 2000);
  });
}

// A shared example can override the browser preference without changing it.
const agent = document.getElementById("agent");
const agentNames = Object.fromEntries([...agent.options].map(option => [option.value, option.text]));
function preferredAgent() {
  const linked = new URLSearchParams(location.search).get("agent");
  if (Object.hasOwn(agentNames, linked)) return linked;
  let saved;
  try { saved = localStorage.getItem("raca:agent"); } catch {}
  if (saved === "0") return "claude";
  if (saved === "1") return "codex";
  return Object.hasOwn(agentNames, saved) ? saved : "codex";
}

function renderAgent() {
  const selected = agent.value;
  for (const scope of document.querySelectorAll("[data-supported]")) {
    const supported = scope.dataset.supported.split(" ").filter(Boolean);
    const limited = supported.length && !supported.includes(selected);
    const token = scope.querySelector("[data-invoke]");
    token.hidden = Boolean(limited);
    scope.querySelector("[data-support-note]").hidden = !limited;
  }
  document.querySelector(".notice").hidden = selected !== "other";
  for (const panel of document.querySelectorAll("[data-agents]")) {
    const allowed = panel.dataset.agents.split(" ").filter(Boolean);
    const unavailable = allowed.length && !allowed.includes(selected);
    const note = panel.querySelector(".agent-note");
    note.hidden = !unavailable;
    if (unavailable) {
      const names = allowed.map(key => agentNames[key]).join(" or ");
      note.textContent = (panel.matches(".story") ? "This scenario" : "This example") + " requires " + names + ". ";
      const use = document.createElement("button");
      use.textContent = "Switch to " + agentNames[allowed[0]];
      use.addEventListener("click", () => {
        agent.value = allowed[0];
        agent.dispatchEvent(new Event("change"));
      });
      note.append(use);
    }
    panel.querySelectorAll("[data-copy]").forEach(button => { button.hidden = Boolean(unavailable); });
    panel.dataset.preview = unavailable ? allowed[0] : selected;
    for (const label of panel.querySelectorAll("[data-agent-name]")) {
      label.textContent = agentNames[panel.dataset.preview];
    }
  }
  for (const token of document.querySelectorAll("[data-invoke]")) {
    const key = token.closest("[data-agents]")?.dataset.preview || selected;
    const name = token.dataset.invoke;
    if (key === "other") {
      token.textContent = token.closest(".card") ? name :
        "Use the " + name + " skill." + (token.nextSibling?.textContent.trim() ? "\n" : "");
    } else {
      token.textContent = (key === "codex" ? "$" : "/") + name;
    }
  }
}
agent.closest("label").hidden = false;
agent.addEventListener("change", () => {
  try { localStorage.setItem("raca:agent", agent.value); } catch {}
  const url = new URL(location.href);
  if (url.searchParams.has("agent")) {
    url.searchParams.set("agent", agent.value);
    history.replaceState(null, "", url);
  }
  renderAgent();
});
function restoreAgent() {
  agent.value = preferredAgent();
  renderAgent();
}
restoreAgent();
window.addEventListener("pageshow", restoreAgent);
