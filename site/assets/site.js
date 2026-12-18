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
  const haystack = text.toLowerCase();
  const terms = search.value.toLowerCase().trim().replaceAll("$raca-", "/raca-");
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
    examples: JSON.parse(card.dataset.search),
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
    catalog.querySelector("[role=status]").textContent = total + (total === 1 ? " skill" : " skills");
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
  const index = panels.map(panel => panel.textContent);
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
      if (reader.getBoundingClientRect().top < 0 || mobile.matches) reader.scrollIntoView();
    }
  }
  function filter() {
    let total = 0;
    links.forEach((link, i) => {
      link.hidden = !matches(index[i]);
      if (!link.hidden) total++;
    });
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
  switchButtons("[data-agent]", button => {
    const slug = button.parentElement.dataset.slug;
    for (const panel of panels) {
      const code = panel.querySelector("code");
      if (!code.dataset.original) code.dataset.original = code.textContent;
      const prompt = code.dataset.original;
      if (prompt.startsWith("/" + slug)) code.textContent = button.dataset.agent + prompt.slice(1);
    }
  }, "raca:agent");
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
    const text = code ? code.textContent : new URL("#" + button.closest("article").id, location.href).href;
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
