#!/usr/bin/env python3
"""Build the public skill catalog from the guides alongside the skills."""

import argparse
import hashlib
from html import escape
import json
from pathlib import Path
import re
import shutil
import sys
from textwrap import dedent


ROOT = Path(__file__).resolve().parents[1]
SKILLS = ROOT / "skills"
SITE = ROOT / "site"
DIST = ROOT / "dist"
GUIDE = Path("references/public-guide.json")
SLUG = re.compile(r"[a-z0-9]+(?:-[a-z0-9]+)*")
PRIVATE_DETAIL = re.compile(
    r"/(?:Users|home)/[^/\s]+/|@worldbank\.org\b|"
    r"github_pat_[A-Za-z0-9_]{20,}|gh[pousr]_[A-Za-z0-9]{20,}|"
    r"-----BEGIN [A-Z ]*PRIVATE KEY-----",
    re.IGNORECASE,
)


def source_revision(folder):
    """Change whenever the skill or its support files change."""
    digest = hashlib.sha256()
    for path in sorted(folder.rglob("*")):
        relative = path.relative_to(folder)
        if path.is_symlink():
            raise ValueError(f"{folder.name}: symlinks are unsupported in skill folders")
        if not path.is_file() or relative == GUIDE:
            continue
        if any(part.startswith(".") or part == "__pycache__" for part in relative.parts):
            continue
        data = path.read_bytes()
        if path.suffix.lower() in {".md", ".txt", ".py", ".sh", ".json", ".yaml", ".yml"}:
            data = data.replace(b"\r\n", b"\n")
        digest.update(relative.as_posix().encode() + b"\0")
        digest.update(hashlib.sha256(data).digest())
    return digest.hexdigest()


def require_text(item, fields, label):
    for field in fields:
        if not isinstance(item.get(field), str) or not item[field].strip():
            raise ValueError(f"{label}: {field} must be nonempty text")


def read_guide(folder, review=False):
    label = folder.name
    path = folder / GUIDE
    if not path.is_file():
        raise ValueError(f"{label}: add {GUIDE} with an example for every supported option")
    source = path.read_text(encoding="utf-8")
    if PRIVATE_DETAIL.search(source):
        raise ValueError(f"{label}: possible private detail in public guide")
    guide = json.loads(source)
    if not isinstance(guide, dict):
        raise ValueError(f"{label}: guide must be a JSON object")
    require_text(guide, ("title", "category", "summary", "intro", "activation"), label)
    options = guide.get("options")
    if not isinstance(options, dict) or not options:
        raise ValueError(f"{label}: list the supported options")
    for key, name in options.items():
        if not SLUG.fullmatch(key) or not isinstance(name, str) or not name.strip():
            raise ValueError(f"{label}: invalid option {key!r}")
    examples = guide.get("examples")
    if not isinstance(examples, list) or not examples:
        raise ValueError(f"{label}: add examples for the supported options")
    covered = set()
    for index, example in enumerate(examples, 1):
        context = f"{label} example {index}"
        if not isinstance(example, dict):
            raise ValueError(f"{context}: example must be a JSON object")
        require_text(example, ("title", "prompt", "result"), context)
        if "sample" in example:
            require_text(example, ("sample",), context)
        if "then" in example:
            require_text(example, ("then",), context)
        keys = example.get("covers")
        if not isinstance(keys, list) or not keys or any(
            not isinstance(key, str) or key not in options for key in keys
        ):
            raise ValueError(f"{context}: covers must list supported option IDs")
        covered.update(keys)
    missing = options.keys() - covered
    if missing:
        raise ValueError(f"{label}: missing examples for {', '.join(sorted(missing))}")
    revision = source_revision(folder)
    if review:
        guide["sourceRevision"] = revision
        path.write_text(json.dumps(guide, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    elif guide.get("sourceRevision") != revision:
        raise ValueError(
            f"{label}: source changed. Review the options and examples, then run "
            f"python3 site/build.py --review {label}"
        )
    return dict(guide, slug=label)


def page(title, description, content, prefix="./", current=""):
    catalog_current = ' aria-current="page"' if current == "catalog" else ""
    install_current = ' aria-current="page"' if current == "install" else ""
    home = prefix
    return dedent(f"""\
        <!doctype html>
        <html lang="en">
        <head>
          <meta charset="utf-8">
          <meta name="viewport" content="width=device-width, initial-scale=1">
          <meta name="description" content="{escape(description)}">
          <meta name="theme-color" content="#132630">
          <title>{escape(title)}</title>
          <link rel="icon" href="{prefix}assets/mark.svg" type="image/svg+xml">
          <link rel="stylesheet" href="{prefix}assets/style.css">
          <script src="{prefix}assets/site.js" defer></script>
        </head>
        <body>
          <a class="skip" href="#main">Skip to content</a>
          <header class="top">
            <div class="wrap top-inner">
              <a class="brand" href="{home}"><img src="{prefix}assets/mark.svg" width="34" height="34" alt="">RACA <span>Skills</span></a>
              <nav aria-label="Main navigation">
                <a href="{home}#catalog"{catalog_current}>Skills</a>
                <a href="{prefix}install/"{install_current}>Install</a>
              </nav>
            </div>
          </header>
          <main id="main">{content}</main>
          <footer class="wrap footer"><span>RACA Skills</span><span>By Andrés Castañeda</span></footer>
        </body>
        </html>
        """)


def skill_card(guide):
    slug = guide["slug"]
    category = escape(guide["category"])
    icon = {"code reading": "⌘", "clarity": "≋", "skill building": "+"}.get(
        guide["category"].lower(), "✳"
    )
    search = " ".join(
        [slug, guide["title"], guide["category"], guide["summary"], guide["intro"],
         *guide["options"].values(),
         *(example[field] for example in guide["examples"] for field in ("title", "prompt", "result")),
         *(example.get("then", "") for example in guide["examples"])]
    )
    return f"""
        <article class="card" data-skill data-category="{category}" data-search="{escape(search)}">
          <div class="card-top"><span class="card-icon" aria-hidden="true">{icon}</span><span class="category">{category}</span></div>
          <p class="skill-id">{slug}</p>
          <h3><a href="skills/{slug}/">{escape(guide["title"])}</a></h3>
          <p>{escape(guide["summary"])}</p>
          <div class="card-foot"><span>{len(guide["examples"])} examples</span><a href="skills/{slug}/" aria-label="Read the {escape(guide["title"])} guide">Read guide</a></div>
        </article>
        """


def home_page(guides):
    cards = "\n".join(skill_card(guide) for guide in guides)
    filters = "".join(
        f'<option>{escape(value)}</option>' for value in sorted({guide["category"] for guide in guides})
    )
    return page(
        "RACA Skills · Make work easier",
        "Reusable agent skills for understanding code, getting clear answers, and automating tasks you repeat.",
        f"""
        <section class="hero">
          <div class="wrap hero-inner">
            <div class="hero-copy">
              <h1>Make the workday<br><em>a little easier.</em></h1>
              <p>Understand unfamiliar code, get a clearer answer, or turn a task you repeat into something your agent can do again.</p>
              <div class="actions"><a class="button primary" href="#catalog">Explore skills</a><a class="button secondary" href="install/">Set up your agent</a></div>
            </div>
            <div class="workbench" aria-label="Interactive Code Story preview">
              <div class="workbench-top"><span class="workbench-icon" aria-hidden="true">⌘</span><strong>Try Code Story</strong><span class="sample-label">Sample</span></div>
              <div class="demo-tabs" aria-label="Explanation depth">
                <button type="button" aria-pressed="true" data-demo="overview">First read</button>
                <button type="button" aria-pressed="false" data-demo="deeper">Go deeper</button>
                <button type="button" aria-pressed="false" data-demo="zoom">Zoom in</button>
              </div>
              <div class="demo-pane" aria-live="polite">
                <code data-demo-prompt>/raca-code-story poverty.R</code>
                <strong data-demo-title>Find who falls below the line</strong>
                <p data-demo-output>The script compares each household’s income with the poverty line, then adds survey weights to estimate the poverty rate.</p>
              </div>
              <div class="workbench-foot"><a href="skills/raca-code-story/">See the Code Story guide</a></div>
            </div>
          </div>
        </section>
        <section class="wrap catalog" id="catalog" aria-labelledby="catalog-title">
          <div class="section-head"><div><h2 id="catalog-title">Find a skill</h2><p>Pick a task and start with a prompt you can copy.</p></div><span class="result-count" data-count aria-live="polite">{len(guides)} skills</span></div>
          <div class="filters" data-filters hidden>
            <div class="search"><label class="visually-hidden" for="skill-search">Search skills and examples</label><input type="search" id="skill-search" placeholder="Search skills and examples"></div>
            <label class="visually-hidden" for="skill-category">Category</label><select id="skill-category"><option value="">All categories</option>{filters}</select>
          </div>
          <div class="cards">{cards}</div>
          <p class="empty" data-empty hidden>No skills match. <button type="button" data-clear>Clear filters</button></p>
        </section>
        """,
        current="catalog",
    )


def skill_page(guide):
    options = guide["options"]
    snippets = []
    option_links = []
    first_id = {}
    for index, example in enumerate(guide["examples"], 1):
        sample = example.get("sample")
        details = (
            f'<details><summary>See a sample excerpt</summary><pre>{escape(sample)}</pre></details>'
            if sample else ""
        )
        follow_up = (
            f'<p>Then, in the same conversation, type:</p><div class="command"><pre><code>{escape(example["then"])}</code></pre><button type="button" data-copy hidden>Copy</button></div>'
            if example.get("then") else ""
        )
        for key in example["covers"]:
            first_id.setdefault(key, index)
        snippets.append(f"""
        <article class="example" id="example-{index}">
          <p class="category">{escape(" / ".join(options[key] for key in example["covers"]))}</p>
          <h3>{escape(example["title"])}</h3>
          <div class="command"><pre><code>{escape(example["prompt"])}</code></pre><button type="button" data-copy hidden>Copy</button></div>{follow_up}
          <p>{escape(example["result"])}</p>{details}
        </article>""")
    for key, name in options.items():
        option_links.append(f'<li><a href="#example-{first_id[key]}">{escape(name)}</a></li>')
    title = escape(guide["title"])
    if all(example["prompt"].startswith("/" + guide["slug"]) for example in guide["examples"]):
        usage = "Every prompt below starts the skill by its name, as typed in Claude Code."
        if any(example.get("then") for example in guide["examples"]):
            usage += " A follow-up under a prompt is typed later in the same conversation."
    else:
        usage = "Some prompts continue a conversation you’ve already started."
    content = f"""
        <section class="guide-hero">
          <div class="wrap">
            <a class="back-link" href="../../#catalog">All skills</a>
            <p class="category">{escape(guide["category"])}</p>
            <h1>{title}</h1>
            <p class="guide-intro">{escape(guide["intro"])}</p>
            <div class="activation"><code>{guide["slug"]}</code><span>{escape(guide["activation"])}</span></div>
          </div>
        </section>
        <div class="wrap guide-layout">
          <aside class="guide-index"><h2>Options</h2><ul>{"".join(option_links)}</ul></aside>
          <section class="examples" aria-label="{title} examples">
            <h2>Try these prompts</h2>
            <p>Use these with the skill installed in your agent. {usage}</p>
            {"".join(snippets)}
          </section>
        </div>
        """
    return page(f"{guide['title']} · RACA Skills", guide["summary"], content, prefix="../../")


def install_page():
    content = """
        <section class="guide-hero">
          <div class="wrap">
            <a class="back-link" href="../#catalog">All skills</a>
            <h1>Set up your agent</h1>
            <p class="guide-intro">Install once. Your agents read from one checkout, so pulling updates keeps them in sync.</p>
          </div>
        </section>
        <section class="wrap install-content">
          <h2>Get the collection</h2>
          <p>The GitHub repository is private. You need access to clone it and install the skills.</p>
          <div class="command"><pre><code>git clone https://github.com/randrescastaneda/raca-skills.git
cd raca-skills</code></pre><button type="button" data-copy hidden>Copy</button></div>
          <h2>Link the skills</h2>
          <p>From the repository root, preview the changes, then choose all agents or the ones you use.</p>
          <div class="install-grid">
            <article class="example"><h3>Preview</h3><div class="command"><pre><code>bash install.sh --dry-run</code></pre><button type="button" data-copy hidden>Copy</button></div><p>See the links and backups the installer would make.</p></article>
            <article class="example"><h3>All agents</h3><div class="command"><pre><code>bash install.sh</code></pre><button type="button" data-copy hidden>Copy</button></div><p>Link the collection for Claude Code, Codex, Kilo Code, and Posit Assistant. GitHub Copilot reads the Claude or Codex skill folder.</p></article>
            <article class="example"><h3>Selected agents</h3><div class="command"><pre><code>bash install.sh --agents claude,codex</code></pre><button type="button" data-copy hidden>Copy</button></div><p>Choose any combination of <code>claude</code>, <code>codex</code>, <code>kilo</code>, and <code>posit</code>.</p></article>
          </div>
          <h2>Try a prompt</h2>
          <p>Open a guide and copy a prompt into your agent. Pull from GitHub to pick up edits. Run the installer again to link any newly added skills.</p>
          <a class="button dark" href="../#catalog">Browse skill guides</a>
        </section>
        """
    return page("Install · RACA Skills", "Set up RACA Skills in your agent.", content,
                prefix="../", current="install")


def write_page(relative, markup):
    destination = DIST / relative
    destination.parent.mkdir(parents=True, exist_ok=True)
    destination.write_text(markup, encoding="utf-8")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--review", metavar="SKILL", help="record a reviewed public guide")
    args = parser.parse_args()
    try:
        folders = sorted(folder for folder in SKILLS.iterdir() if (folder / "SKILL.md").is_file())
        for folder in folders:
            if not folder.name.startswith("raca-") or not SLUG.fullmatch(folder.name):
                raise ValueError(f"Invalid skill folder name: {folder.name}")
        if args.review:
            folder = next((folder for folder in folders if folder.name == args.review), None)
            if folder is None:
                raise ValueError(f"Unknown skill: {args.review}")
            read_guide(folder, review=True)
            print(f"Recorded documentation review for {folder.name}")
            return 0
        if not folders:
            raise ValueError("No skills found")
        guides = [read_guide(folder) for folder in folders]
    except (OSError, ValueError) as error:
        print(f"Catalog build failed: {error}", file=sys.stderr)
        return 1
    if DIST.exists():
        shutil.rmtree(DIST)
    shutil.copytree(SITE / "assets", DIST / "assets")
    write_page("index.html", home_page(guides))
    write_page("install/index.html", install_page())
    write_page(".nojekyll", "")
    for guide in guides:
        write_page(f"skills/{guide['slug']}/index.html", skill_page(guide))
    print(f"Built {len(guides)} skill guides and {sum(len(g['examples']) for g in guides)} examples.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
