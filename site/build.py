#!/usr/bin/env python3
"""Build the public skill catalog from the guides alongside the skills."""

import argparse
import hashlib
from html import escape
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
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


def untracked_review_copies():
    """Only local comparison copies beside their originals can skip the guide check."""
    try:
        names = subprocess.check_output(
            ["git", "ls-files", "--others", "-z", "--", ":(glob)skills/**/*-reviewed.*"],
            cwd=ROOT, stderr=subprocess.DEVNULL,
        )
    except (OSError, subprocess.CalledProcessError):
        return set()  # Without Git confirmation, count every file as usual.

    copies = set()
    for name in names.split(b"\0"):
        if not name:
            continue
        path = ROOT / os.fsdecode(name)
        if path.stem.endswith("-reviewed"):
            original = path.with_name(path.stem.removesuffix("-reviewed") + path.suffix)
            if original.is_file():
                copies.add(path)
    return copies


def source_revision(folder, review_copies=None):
    """Change whenever the skill or its support files change."""
    if review_copies is None:
        review_copies = untracked_review_copies()
    digest = hashlib.sha256()
    for path in sorted(folder.rglob("*")):
        relative = path.relative_to(folder)
        if path.is_symlink():
            raise ValueError(f"{folder.name}: symlinks are unsupported in skill folders")
        if not path.is_file() or relative == GUIDE or path in review_copies:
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


AGENTS = {"codex": "Codex", "claude": "Claude Code", "copilot": "Copilot (VS Code)", "other": "Other"}


def read_guide(folder, review=False, *, review_copies=None):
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
    supported = guide.get("agents", list(AGENTS))
    if not isinstance(supported, list) or not supported or any(
        not isinstance(key, str) or key not in AGENTS for key in supported
    ):
        raise ValueError(f"{label}: invalid supported agents")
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
        if "requires" in example and example["requires"] not in supported:
            raise ValueError(f"{context}: unknown agent")
        if "group" in example:
            require_text(example, ("group",), context)
        if "reply" in example:
            require_text(example, ("reply", "then"), context)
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
    revision = source_revision(folder, review_copies)
    if review:
        guide["sourceRevision"] = revision
        path.write_text(json.dumps(guide, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    elif guide.get("sourceRevision") != revision:
        raise ValueError(
            f"{label}: source changed. Review the options and examples, then run "
            f"python3 site/build.py --review {label}"
        )
    return dict(guide, slug=label)


REPO = "https://github.com/randrescastaneda/raca-skills"
ICONS = {
    "code": '<path d="m7 7-5 5 5 5m10-10 5 5-5 5M14 4l-4 16"/>',
    "dispatch": '<rect x="9" y="2" width="6" height="6" rx="1.5"/><path d="M12 8v4M5 16v-4h14v4"/><rect x="2" y="16" width="6" height="6" rx="1.5"/><rect x="16" y="16" width="6" height="6" rx="1.5"/>',
    "chat": '<path d="M21 11a9 8 0 0 1-12.5 7.4L3 21l1.4-5.6A9 8 0 1 1 21 11Z"/><path d="M8 9.5h8m-8 3.5h5"/>',
    "handoff": '<path d="M3 8h17l-4-4m5 12H4l4 4"/>',
    "chart": '<path d="M4 20v-5m5 5V9m5 11V4m5 16V11"/>',
    "new": '<path d="m3 7 9-4 9 4-9 4zM3 12l9 4 3-1.4M3 17l9 4 2-1m5-6v7m-3.5-3.5h7"/>',
    "review": '<circle cx="10" cy="10" r="7.5"/><path d="m16 16 5 5M7 10l2 2 4-4"/>',
    "loop": '<path d="M21 10a9 9 0 0 0-16-4L3 9m0-6v6h6m-6 5a9 9 0 0 0 16 4l2-3m0 6v-6h-6m-6-3 2 2 4-4"/>',
    "box": '<path d="m12 2 9 5v10l-9 5-9-5V7zm0 20V12L3 7m9 5 9-5M7.5 4.5l9 5"/>',
    "book": '<path d="M12 6C9 4 6 4 2 4v15c4 0 7 0 10 2 3-2 6-2 10-2V4c-4 0-7 0-10 2Zm0 0v15"/>',
    "search": '<circle cx="10.5" cy="10.5" r="7.5"/><path d="m16 16 5 5"/>',
    "list": '<path d="M8 5h13M8 12h13M8 19h13M3 5h.5M3 12h.5M3 19h.5"/>',
    "grid": ''.join(f'<rect x="{x}" y="{y}" width="7" height="7" rx="1.3"/>' for x in (3,14) for y in (3,14)),
    "copy": '<rect x="8" y="8" width="13" height="13" rx="2"/><path d="M15 5V4a1 1 0 0 0-1-1H5a2 2 0 0 0-2 2v9a1 1 0 0 0 1 1h1"/>',
    "link": '<path d="m9 15 6-6m-5-2 3-3a5 5 0 0 1 7 7l-3 3m-3 3-3 3a5 5 0 0 1-7-7l3-3"/>',
    "terminal": '<path d="m4 5 7 7-7 7m9-1h7"/>',
    "github": '<path fill="currentColor" stroke="none" d="M12 .5a12 12 0 0 0-3.8 23.4c.6.1.8-.3.8-.6v-2.2c-3.3.7-4-1.4-4-1.4-.5-1.4-1.3-1.8-1.3-1.8-1.1-.7.1-.7.1-.7 1.2.1 1.8 1.3 1.8 1.3 1.1 1.9 2.8 1.3 3.5 1 .1-.8.4-1.3.8-1.6-2.7-.3-5.5-1.3-5.5-6A4.7 4.7 0 0 1 5.7 8.7c-.1-.3-.5-1.6.1-3.3 0 0 1-.3 3.3 1.2a11.5 11.5 0 0 1 6 0c2.3-1.5 3.3-1.2 3.3-1.2.6 1.7.2 3 .1 3.3a4.7 4.7 0 0 1 1.3 3.3c0 4.6-2.8 5.6-5.5 5.9.4.4.8 1.1.8 2.2v3.2c0 .3.2.7.8.6A12 12 0 0 0 12 .5Z"/>',
}


def icon(key):
    return (f'<svg aria-hidden="true" viewBox="0 0 24 24" fill="none" stroke="currentColor" '
            f'stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round">{ICONS[key]}</svg>')


def badge(guide):
    key = guide.get("icon")
    if not isinstance(key, str) or key not in ICONS:
        key = "box"
    style = "magnifier" if key == "search" else key
    return f'<span class="badge {style}">{icon(key)}</span>'


def count(number, noun):
    return f"{number} {noun}" + ("" if number == 1 else "s")


def asset_name(name):
    """Prevent cached scripts or styles from running against newer markup."""
    path = SITE / "assets" / name
    digest = hashlib.sha256(path.read_bytes()).hexdigest()[:12]
    return f"{path.stem}.{digest}{path.suffix}"


def page(title, description, content, prefix="./", current="catalog"):
    def nav(key):
        return ' aria-current="page"' if key == current else ""

    return dedent(f"""\
        <!doctype html>
        <html lang="en">
        <head>
          <meta charset="utf-8">
          <meta name="viewport" content="width=device-width, initial-scale=1">
          <meta name="description" content="{escape(description)}">
          <title>{escape(title)}</title>
          <link rel="icon" href="{prefix}assets/mark.svg" type="image/svg+xml">
          <link rel="stylesheet" href="{prefix}assets/{asset_name('style.css')}">
          <script src="{prefix}assets/{asset_name('site.js')}" defer></script>
        </head>
        <body>
          <a class="skip" href="#main">Skip to content</a>
          <header>
            <div class="wrap bar">
              <a class="brand" href="{prefix}"><img src="{prefix}assets/mark.svg" width="36" height="36" alt="">RACA Skills</a>
              <label class="agent" hidden>
                Coding agent
                <span><select id="agent" aria-label="Coding agent">
                  {"".join(f'<option value="{key}">{value}</option>' for key,value in AGENTS.items())}
                </select></span>
              </label>
              <nav aria-label="Main navigation">
                <a href="{prefix}"{nav("catalog")}>Skills</a>
                <a href="{prefix}scenarios/"{nav("scenarios")}>Scenarios</a>
                <a href="{prefix}install/"{nav("install")}>Install</a>
                <a href="{REPO}" aria-label="GitHub">{icon("github")}<span>GitHub</span></a>
              </nav>
            </div>
          </header>
          <div class="notice" role="status" hidden>Other uses a plain-language request. If your agent requires a command, select the named skill in its menu first.</div>
          <main id="main">{content}</main>
          <footer class="wrap"><span>RACA Skills by Andrés Castañeda</span><a href="{REPO}">View on GitHub</a></footer>
        </body>
        </html>
        """)


def search_box(label):
    return f"""<label class="search" hidden>{icon("search")}
      <input type="search" aria-label="{label}" placeholder="{label}" aria-keyshortcuts="/">
      <kbd aria-hidden="true">/</kbd></label>"""


def supported_command(guide, card=False):
    slug = guide["slug"]
    keys = guide.get("agents", [])
    note = " or ".join(AGENTS[k] for k in keys)
    if not card:
        note = "Choose " + note + " to use this skill."
    return (f'<span data-supported="{" ".join(keys)}">'
            f'<code data-invoke="{slug}">{slug if card else "/" + slug}</code>'
            f'<span data-support-note hidden>{note}</span></span>')


def collection_version():
    """Use only reachable release tags, including annotated and lightweight tags."""
    try:
        tags = subprocess.check_output(
            ["git", "tag", "--merged", "HEAD", "--sort=-version:refname"],
            cwd=ROOT, text=True, stderr=subprocess.DEVNULL,
        )
    except (OSError, subprocess.CalledProcessError):
        return None
    return next((t for t in tags.splitlines() if re.fullmatch(r"v\d+\.\d+\.\d+", t)), None)


def skill_version(guide, release):
    # The repository versions the entire collection, including public examples.
    # Don't attribute a new or locally modified guide to an earlier release.
    if release:
        path = f"skills/{guide['slug']}/{GUIDE.as_posix()}"
        previous = subprocess.run(["git", "show", f"{release}:{path}"], cwd=ROOT,
                                  capture_output=True)
        if (previous.returncode == 0 and
                previous.stdout.splitlines() == (ROOT / path).read_bytes().splitlines()):
            return release
        return "Unreleased"
    return "Revision " + guide["sourceRevision"][:8]


def version_label(guide, detailed=False):
    version = guide["version"]
    revision = guide["sourceRevision"][:8]
    text = f'<span class="version" title="Skill revision {revision}">{version}</span>'
    if detailed and version.startswith("v"):
        text = (f'<a href="{REPO}/tree/{version}/skills/{guide["slug"]}">RACA Skills {version}</a>'
                f' · Skill revision <code>{revision}</code>')
    elif detailed and version == "Unreleased":
        text += f' · Skill revision <code>{revision}</code>'
    return text


def read_scenarios(path, skills):
    source = path.read_text(encoding="utf-8")
    cases = json.loads(source)
    if not isinstance(cases, list) or not cases or PRIVATE_DETAIL.search(source):
        raise ValueError("Expected a nonempty list of public scenarios")
    seen = set()
    for i, case in enumerate(cases, 1):
        label = f"Scenario {i}"
        if not isinstance(case, dict):
            raise ValueError(f"{label}: expected an object")
        require_text(case, ("slug", "topic", "title", "summary", "setup", "outcome"), label)
        if not SLUG.fullmatch(case["slug"]) or case["slug"] in seen:
            raise ValueError(f"{label}: invalid or duplicate slug")
        seen.add(case["slug"])
        if not isinstance(case.get("steps"), list):
            raise ValueError(f"{label}: missing steps")
        agents = set(AGENTS)
        names = set()
        for step in case["steps"]:
            if not isinstance(step, dict):
                raise ValueError(f"{label}: expected a step object")
            require_text(step, ("skill", "title", "text", "prompt"), label)
            for field in ("sample", "followup"):
                if field in step:
                    require_text(step, (field,), label)
            name = step["skill"]
            if name not in skills:
                raise ValueError(f"{label}: unknown skill {name}")
            names.add(name)
            agents.intersection_update(skills[name].get("agents", AGENTS))
        if len(names) < 2 or not agents:
            raise ValueError(f"{label}: use at least two skills with a common agent")
        case["agents"] = " ".join(key for key in AGENTS if key in agents)
    return cases


def scenario_card(case, skills):
    steps = case["steps"]
    names = list(dict.fromkeys(s["skill"] for s in steps))
    titles = " · ".join(escape(skills[name]["title"]) for name in names)
    topic = escape(case["topic"])
    search = escape(" ".join([case["setup"], case["outcome"]] +
                             [" ".join(s.values()) for s in steps]))
    return f"""
      <article class="card story-card" data-category="{topic}" data-intro="{search}">
        <div class="card-top"><span>{topic}</span>
          <span class="category">{count(len(names), "skill")}</span>
        </div>
        <h2><a href="{case['slug']}/">{escape(case["title"])}</a></h2>
        <p>{escape(case["summary"])}</p>
        <div class="card-foot">{titles}</div>
      </article>"""


def scenarios_page(cases, skills):
    topics = dict.fromkeys(c["topic"] for c in cases)
    filters = "".join(f'<button data-filter="{escape(t)}" aria-pressed="false">{escape(t)}</button>'
                      for t in topics)
    summary = "See how each result shapes the next decision. Open any step’s prompts to try it yourself."
    return page("Project scenarios · RACA Skills", summary, f"""
      <section class="hero stories">
        <div class="wrap hero-inner">
          <div>
            <h1>Project scenarios</h1>
            <p>{summary}</p>
            {search_box("Search projects, topics or skills")}
          </div>
          <img src="../assets/layers.svg" alt="" width="540" height="300">
        </div>
      </section>
      <section class="wrap catalog" data-noun="scenario" aria-label="Scenarios">
        <div class="toolbar" hidden>
          <div class="filters" role="group" aria-label="Topic">
            <button data-filter="" aria-pressed="true">All scenarios <span>{len(cases)}</span></button>{filters}
          </div>
        </div>
        <p role="status" class="sr">{count(len(cases), "scenario")}</p>
        <div class="cards">{"".join(scenario_card(c, skills) for c in cases)}</div>
        <p class="empty" hidden>No matching scenarios. <button data-clear>Clear filters</button></p>
      </section>""", prefix="../", current="scenarios")


def scenario_page(case, skills, cases):
    links, sections = [], []
    for i, step in enumerate(case["steps"], 1):
        slug = step["skill"]
        guide = skills[slug]
        name = escape(guide["title"])
        title = escape(step["title"])
        links.append(f'<a href="#step-{i}">{badge(guide)}<span>{title}<small>{name}</small></span></a>')
        sample = reply(step["sample"], "Worked example") if "sample" in step else ""
        prompts = command(step["prompt"], "Send to", slug)
        if "followup" in step:
            prompts += command(step["followup"], "After the task finishes, return to", slug)
        sections.append(f"""
          <section id="step-{i}" class="step">
            <a class="skill-ref" href="../../skills/{slug}/">{name} {version_label(guide)}</a>
            <h2>{title}</h2>
            <p>{escape(step["text"])}</p>
            {sample}
            <details class="try-step">
              <summary>{"Show prompts" if "followup" in step else "Show prompt"}</summary>
              {prompts}
            </details>
          </section>""")
    others = sorted((c for c in cases if c != case),
                    key=lambda c: c["topic"] != case["topic"])[:2]
    related = "".join(f'<a href="../{c["slug"]}/">{escape(c["title"])}</a>' for c in others)
    return page(f"{case['title']} · RACA Skills", case["summary"], f"""
      <article class="wrap guide story" data-agents="{case["agents"]}">
        <div class="crumb"><a href="../">All scenarios</a> / {escape(case["topic"])}</div>
        <h1>{escape(case["title"])}</h1>
        <p class="summary">{escape(case["summary"])}</p>
        <div class="story-body">
          <aside>
            <nav aria-label="Project steps">{"".join(links)}<a href="#outcome">The decision</a></nav>
            <a class="install-link" href="../../install/">Install the skills</a>
          </aside>
          <div>
            <p>{escape(case["setup"])}</p>
            <p class="adapt">These results are illustrative. Substitute your own files and check each result before continuing.</p>
            <div class="agent-note" role="status" hidden></div>
            {"".join(sections)}
            <section id="outcome"><h2>The decision</h2><p>{escape(case["outcome"])}</p></section>
            <nav class="related" aria-label="More scenarios">{related}<a href="../">All scenarios</a></nav>
          </div>
        </div>
      </article>""", prefix="../../", current="scenarios")


def scenario_links(guide, cases):
    links = "".join(f'<a href="../../scenarios/{c["slug"]}/#step-{i}">{escape(c["title"])}</a>'
                    for c in cases for i, s in enumerate(c["steps"], 1) if s["skill"] == guide["slug"])
    if not links:
        return ""
    return (f'<details name="about"><summary>Project scenarios</summary>'
            f'<nav class="related" aria-label="Project scenarios">{links}</nav></details>')


def skill_card(guide):
    slug = guide["slug"]
    category = escape(guide["category"])
    # Keep the search index in guide order so a match can open its example.
    search = [" ".join([*(guide["options"][k] for k in example["covers"]),
                        *(example.get(k, "") for k in ("title", "prompt", "then", "result", "group", "reply", "sample"))])
              for example in guide["examples"]]
    return f"""
      <article class="card" data-category="{category}"
               data-intro="{escape(guide['intro'])}" data-search="{escape(json.dumps(search, ensure_ascii=False))}">
        <div class="card-top">{badge(guide)}{version_label(guide)}<span class="category">{category}</span></div>
        <h2><a href="skills/{slug}/">{escape(guide["title"])}</a></h2>
        <p>{escape(guide["summary"])}</p>
        <div class="card-foot">{supported_command(guide, card=True)}
          <span>{icon("book")}{count(len(guide["examples"]), "example")}</span>
        </div>
      </article>"""


def home_page(guides):
    categories = sorted({g["category"] for g in guides}, key=str.casefold)
    filters = "".join(f'<button data-filter="{escape(c)}" aria-pressed="false">{escape(c)}</button>'
                      for c in categories)
    summary = "Reusable skills for Claude Code, Codex, and other AI agents."
    return page("Skill library · RACA Skills", summary, f"""
      <section class="hero">
        <div class="wrap hero-inner">
          <div>
            <h1>Skill library</h1>
            <p>{summary}</p>
            {search_box("Search skills and examples")}
            <a class="explore" href="scenarios/">{icon("book")} See how skills work together</a>
          </div>
          <img src="assets/layers.svg" alt="" width="540" height="300">
        </div>
      </section>
      <section class="wrap catalog" id="catalog" aria-label="Skills">
        <div class="toolbar" hidden>
          <div class="filters" role="group" aria-label="Category">
            <button data-filter="" aria-pressed="true">All skills <span>{len(guides)}</span></button>{filters}
          </div>
          <div class="switch" role="group" aria-label="Layout">
            <button aria-label="Grid view" title="Grid view" data-view="grid" aria-pressed="true">{icon("grid")}</button>
            <button aria-label="List view" title="List view" data-view="list" aria-pressed="false">{icon("list")}</button>
          </div>
        </div>
        <p role="status" class="sr">{count(len(guides), "skill")}</p>
        <div class="cards">{"".join(skill_card(g) for g in guides)}</div>
        <p class="empty" hidden>No matching skills. <button data-clear>Clear filters</button></p>
      </section>""")


def command(text, label="Prompt", slug=None):
    body = escape(text)
    if slug:
        # Only normalize the leading invocation. Never rewrite arguments or chat replies.
        args = re.sub(r"^[/$]?" + re.escape(slug) + r"(?=\s|$)\s*", "", text)
        body = f'<span data-invoke="{slug}">/{slug}</span>' + (" " + escape(args) if args else "")
        label = f'{label} <span data-agent-name>Claude Code</span>'
    return f"""<div class="command">
      <div><span>{label}</span><button data-copy hidden>{icon("copy")}<span aria-live="polite">Copy</span></button></div>
      <pre><code>{body}</code></pre>
    </div>"""


def reply(text, heading="Sample response"):
    """Render plain text and simple pipe tables. Never accept HTML from guides."""
    parts = []
    lines = text.splitlines()
    while lines:
        if lines[0].startswith("|") and lines[0].endswith("|"):
            rows = []
            while lines and lines[0].startswith("|") and lines[0].endswith("|"):
                cells = lines.pop(0)[1:-1].split("|")
                tag = "td" if rows else "th"
                row = "".join(f"<{tag}>{escape(cell.strip())}</{tag}>" for cell in cells)
                rows.append(f"<tr>{row}</tr>")
            parts.append(f'<div class="table-wrap" tabindex="0"><table>{"".join(rows)}</table></div>')
        else:
            line = lines.pop(0)
            if line.strip():
                parts.append(f'<p>{escape(line)}</p>')
    return f'<section class="reply"><h3>{icon("chat")} {escape(heading)}</h3>{"".join(parts)}</section>'


def example_panel(guide, example, index):
    options = " · ".join(guide["options"][key] for key in example["covers"])
    conversation = command(example["prompt"], "Send to", guide["slug"])
    if "reply" in example:
        conversation += reply(example["reply"])
    if "then" in example:
        conversation += command(example["then"], "Your reply in the same chat")
    if "sample" in example:
        conversation += reply(example["sample"])
    explanation = f'<p>{escape(example["result"])}</p><p class="options">{escape(options)}</p>'
    if "sample" in example:
        explanation = f'<details class="notes"><summary>How this example works</summary>{explanation}</details>'
    required = example.get("requires")
    supported = [required] if required else guide.get("agents", [])
    return f"""
      <article class="example" id="example-{index}" tabindex="-1" data-agents="{' '.join(supported)}">
        <div class="example-top">
          <span>Example {index} of {len(guide["examples"])}</span>
          <button data-link hidden>{icon("link")}<span aria-live="polite">Copy link</span></button>
        </div>
        <h2>{escape(example["title"])}</h2>
        <div class="agent-note" hidden></div>
        {conversation}{explanation}
      </article>"""


def skill_page(guide, cases):
    title = escape(guide["title"])
    examples = guide["examples"]
    groups = []
    for i, example in enumerate(examples, 1):
        group = example.get("group", "")
        if not groups or groups[-1][0] != group:
            groups.append((group, []))
        groups[-1][1].append(f'<a href="#example-{i}">{escape(example["title"])}</a>')
    links = "".join(f'<div class="topic"><strong>{escape(name)}</strong>{"".join(items)}</div>'
                    for name, items in groups)
    return page(f"{guide['title']} · RACA Skills", guide["summary"], f"""
      <div class="wrap guide">
        <div class="crumb"><a href="../../#catalog">All skills</a> / {escape(guide["category"])}</div>
        <div class="title">{badge(guide)}<h1>{title}</h1></div>
        <p class="version-info">{version_label(guide, detailed=True)}</p>
        <p class="summary">{escape(guide["summary"])}</p>
        <div class="about">
          <details name="about"><summary>How it works</summary><p>{escape(guide["intro"])}</p></details>
          <details name="about"><summary>How to start</summary>
            <p>{supported_command(guide)}</p>
            <p>{escape(guide["activation"])}</p>
            <a href="../../install/">Installation instructions</a></details>
          {scenario_links(guide, cases)}
        </div>
        <div class="reader">
          <aside>
            <details open>
              <summary>Browse examples <span role="status">{len(examples)}</span></summary>
              {search_box("Search examples")}
              <nav aria-label="Examples">{links}</nav>
              <p class="empty" hidden>No matches. <button data-clear>Clear search</button></p>
            </details>
          </aside>
          <div class="panels">
            {"".join(example_panel(guide, e, i) for i, e in enumerate(examples, 1))}
            <nav class="pager" aria-label="Browse matching examples" hidden>
              <button data-prev>Previous example</button><button data-next>Next example</button>
            </nav>
          </div>
        </div>
      </div>""", prefix="../../")


def install_page():
    clone = f"git clone {REPO}.git\ncd raca-skills"
    update = "git pull --ff-only\nbash install.sh"
    return page("Install · RACA Skills", "Link the skills to your agents from one checkout.", f"""
      <div class="wrap install">
        <div class="crumb"><a href="../#catalog">All skills</a> / Installation</div>
        <h1>Install RACA Skills</h1>
        <p class="summary">Keep one copy of the collection and link it to your agents. You’ll need Git and Bash.</p>
        <h2>Get the collection</h2>
        <p>In a terminal, open the folder where you want the skills to live.</p>
        {command(clone, "Clone the repository")}
        <h2>Preview the changes</h2>
        <p>Check which links and backups the installer would create before changing anything.</p>
        {command("bash install.sh --dry-run", "Dry run")}
        <h2>Choose one installation method</h2>
        <p>Install for Claude Code, Codex, Kilo Code, and Posit Assistant together, or specify just the agents you use. GitHub Copilot reads the Codex folder, so keep <code>codex</code> in your list if you use Copilot.</p>
        {command("bash install.sh", "All agents")}
        {command("bash install.sh --agents claude,codex", "Selected agents only")}
        <p>For a custom list, combine <code>claude</code>, <code>codex</code>, <code>kilo</code>, and <code>posit</code> with commas and no spaces.</p>
        <h2>Try a skill</h2>
        <p><a href="../#catalog">Choose a guide</a> and copy a prompt into your agent. Choose your coding agent at the top of the page before copying.</p>
        <h2>Which version am I using?</h2>
        <p>Skills share a collection release. Each guide links to the tagged files
        and shows a short revision for that skill’s instructions and supporting files.
        “Unreleased” means the skill or guide changed since the latest tag.
        To identify your local checkout, run this in the repository folder.</p>
        {command("git describe --tags --always --dirty", "Local version")}
        <h2>Keep skills up to date</h2>
        <p>From the repository folder, pull the latest changes. Rerun the installer to link new skills, keeping the same <code>--agents</code> list if you used one.</p>
        {command(update, "Update all agents")}
      </div>""", prefix="../", current="install")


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
        review_copies = untracked_review_copies()
        if args.review:
            folder = next((folder for folder in folders if folder.name == args.review), None)
            if folder is None:
                raise ValueError(f"Unknown skill: {args.review}")
            read_guide(folder, review=True, review_copies=review_copies)
            print(f"Recorded documentation review for {folder.name}")
            return 0
        if not folders:
            raise ValueError("No skills found")
        guides = sorted(
            (read_guide(folder, review_copies=review_copies) for folder in folders),
            key=lambda g: g["title"].casefold(),
        )
        skills = {g["slug"]: g for g in guides}
        cases = read_scenarios(SITE / "scenarios.json", skills)
        release = collection_version()
        for guide in guides:
            guide["version"] = skill_version(guide, release)
    except (OSError, ValueError) as error:
        print(f"Catalog build failed: {error}", file=sys.stderr)
        return 1
    if DIST.exists():
        shutil.rmtree(DIST)
    shutil.copytree(SITE / "assets", DIST / "assets")
    # Retain plain filenames for links from previously cached catalog pages.
    for name in ("site.js", "style.css"):
        shutil.copyfile(SITE / "assets" / name, DIST / "assets" / asset_name(name))
    write_page("index.html", home_page(guides))
    write_page("install/index.html", install_page())
    write_page(".nojekyll", "")
    write_page("scenarios/index.html", scenarios_page(cases, skills))
    # Keep shared links from the first edition working after consolidation.
    retired = {"real-wages", "tutoring-evidence", "citation-trail", "fairness",
               "survey-labels", "duplicate-joins", "schema-change"}
    for slug in retired - {case["slug"] for case in cases}:
        write_page(f"scenarios/{slug}/index.html",
                   '<!doctype html><html lang="en"><meta charset="utf-8">'
                   '<meta http-equiv="refresh" content="0;url=../">'
                   '<title>Project scenarios</title><a href="../">Browse project scenarios</a></html>')
    for case in cases:
        write_page(f"scenarios/{case['slug']}/index.html", scenario_page(case, skills, cases))
    for guide in guides:
        write_page(f"skills/{guide['slug']}/index.html", skill_page(guide, cases))
    examples = sum(len(g["examples"]) for g in guides)
    print(f"Built {count(len(guides), 'skill guide')}, {count(examples, 'example')} and {count(len(cases), 'scenario')}.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
