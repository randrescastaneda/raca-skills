"use strict";

const demos = {
  overview: {
    prompt: "/raca-code-story poverty.R",
    title: "Find who falls below the line",
    output: "The script compares each household’s income with the poverty line, then adds survey weights to estimate the poverty rate."
  },
  deeper: {
    prompt: "deeper on 2",
    title: "Mark the households below the line",
    output: "The script creates a yes-or-no value for each household. In this example, a household earning 60 falls below the line of 100."
  },
  zoom: {
    prompt: "zoom on line 7",
    title: "Read the comparison by hand",
    output: "The expression income < line asks if 60 is below 100. It returns TRUE. A household earning exactly 100 returns FALSE."
  }
};

const preview = document.querySelector(".workbench");
if (preview) {
  const buttons = [...preview.querySelectorAll("[data-demo]")];
  for (const button of buttons) {
    button.addEventListener("click", () => {
      const demo = demos[button.dataset.demo];
      for (const tab of buttons) {
        tab.setAttribute("aria-pressed", String(tab === button));
      }
      preview.querySelector("[data-demo-prompt]").textContent = demo.prompt;
      preview.querySelector("[data-demo-title]").textContent = demo.title;
      preview.querySelector("[data-demo-output]").textContent = demo.output;
    });
  }
}

const filters = document.querySelector("[data-filters]");
if (filters) {
  const query = filters.querySelector("input");
  const category = filters.querySelector("select");
  const cards = [...document.querySelectorAll("[data-skill]")];
  const count = document.querySelector("[data-count]");
  const empty = document.querySelector("[data-empty]");
  const update = () => {
    const terms = query.value.trim().toLowerCase().split(/\s+/);
    let visible = 0;
    for (const card of cards) {
      const matchesCategory = !category.value || category.value === card.dataset.category;
      const searchText = card.dataset.search.toLowerCase();
      card.hidden = !matchesCategory || !terms.every(term => searchText.includes(term));
      visible += Number(!card.hidden);
    }
    count.textContent = `${visible} ${visible === 1 ? "skill" : "skills"}`;
    empty.hidden = visible !== 0;
  };
  query.addEventListener("input", update);
  category.addEventListener("change", update);
  document.querySelector("[data-clear]").addEventListener("click", () => {
    query.value = "";
    category.value = "";
    update();
    query.focus();
  });
  filters.hidden = false;
}

if (navigator.clipboard?.writeText) {
  for (const button of document.querySelectorAll("[data-copy]")) {
    const code = button.parentElement.querySelector("code");
    let timer;
    button.hidden = false;
    button.addEventListener("click", async () => {
      clearTimeout(timer);
      try {
        await navigator.clipboard.writeText(code.textContent);
        button.textContent = "Copied";
      } catch {
        const range = document.createRange();
        range.selectNodeContents(code);
        window.getSelection().removeAllRanges();
        window.getSelection().addRange(range);
        button.textContent = "Text selected";
      }
      timer = setTimeout(() => { button.textContent = "Copy"; }, 2000);
    });
  }
}
