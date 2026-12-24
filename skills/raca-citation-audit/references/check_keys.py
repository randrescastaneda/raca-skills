#!/usr/bin/env python3
"""Compare the citation keys in a paper or book with its bibliography.

  check_keys.py [--json] FILE_OR_PROJECT ...

Read-only. Quarto and its built-in Pandoc do the parsing, so code, emails and
figure references are not taken for citations. No code in the paper runs.
Exit code: 0 no missing or repeated key, 1 some found, 2 could not check.
"""

import argparse
import json
from pathlib import Path
import re
import shutil
import subprocess
import sys

# Quarto's own reference types, such as @fig-map or @tbl-rates.
CROSSREF = re.compile(r"(fig|tbl|sec|eq|lst|thm|lem|cor|prp|cnj|def|exm|exr|sol|rem|alg|tip|nte|wrn|imp|cau)-", re.I)
INCLUDE = re.compile(r"^\s*{{<\s*include\s+[\"']?([^\"'\s>]+)[\"']?\s*>}}\s*$", re.M)
ENTRY = re.compile(r"^[ \t]*@(\w+)\s*[{(]\s*([^,\s}]+)\s*,", re.M)


class Problem(Exception):
    pass


def quarto(*args, text=None):
    exe = shutil.which("quarto")
    if not exe:
        raise Problem("Quarto is not installed, so the paper cannot be parsed")
    done = subprocess.run([exe, *args], input=text, capture_output=True, text=True, encoding="utf-8")
    if done.returncode:
        lines = re.sub(r"\x1b\[[0-9;]*m", "", done.stderr or done.stdout).strip().splitlines() or ["no message"]
        raise Problem("Quarto says: " + next((line for line in lines if "error" in line.lower()), lines[0])[:400])
    return done.stdout


def documents(folder):
    """What a Quarto project renders, or the drafts lying in an ordinary folder."""
    if (folder / "_quarto.yml").exists() or (folder / "_quarto.yaml").exists():
        return [Path(f) for f in json.loads(quarto("inspect", str(folder)))["files"]["input"]]
    drafts = sorted(folder.glob("[!_]*.qmd")) or sorted(folder.glob("[!_]*.md"))
    if not drafts:
        raise Problem(f"{folder} has no Quarto or Markdown draft")
    return drafts


def full_text(path, seen=()):
    """The file with its included files put in place."""
    if path in seen:
        raise Problem(f"{path.name} includes itself")
    text = path.read_text(encoding="utf-8")

    def put(match):
        name = match[1]
        root = next((p for p in path.parents if (p / "_quarto.yml").exists()), path.parent)
        other = (root / name.lstrip("/") if name.startswith("/") else path.parent / name).resolve()
        if not other.is_file():
            raise Problem(f"{path.name} includes {name}, which does not exist")
        return "\n" + full_text(other, (*seen, path)) + "\n"

    return INCLUDE.sub(put, text)


def walk(node, found):
    if isinstance(node, dict):
        if node.get("t") == "Cite":
            for cite in node["c"][0]:
                found.append((cite["citationId"], cite["citationMode"]["t"]))
        for value in node.values():
            walk(value, found)
    elif isinstance(node, list):
        for value in node:
            walk(value, found)


def double_brackets(node):
    """Keys written as (@key): the brackets are printed twice. [@key] is meant."""
    found = []
    if isinstance(node, dict):
        for value in node.values():
            found += double_brackets(value)
    elif isinstance(node, list):
        for before, mark in zip(node, node[1:]):
            if isinstance(before, dict) and before.get("t") == "Str" and before["c"].endswith("(") and \
                    isinstance(mark, dict) and mark.get("t") == "Cite" and \
                    mark["c"][0][0]["citationMode"]["t"] == "AuthorInText":
                found.append(mark["c"][0][0]["citationId"])
        for value in node:
            found += double_brackets(value)
    return found


def as_list(value):
    return value if isinstance(value, list) else [value] if value else []


def meta_text(node):
    """Plain text of one metadata value in Pandoc's tree."""
    if isinstance(node, dict):
        if node.get("t") == "Str":
            return node["c"]
        if node.get("t") in ("Space", "SoftBreak"):
            return " "
        return meta_text(node.get("c", ""))
    if isinstance(node, list):
        return "".join(map(meta_text, node))
    return node if isinstance(node, str) else ""


def bibliographies(path):
    """The bibliography files that really apply, project settings included."""
    formats = json.loads(quarto("inspect", str(path)))["formats"]
    metadata = next(iter(formats.values()))["metadata"]
    return [(path.parent / name).resolve() for name in as_list(metadata.get("bibliography"))]


def read_bibliography(path):
    if not path.is_file():
        raise Problem(f"the bibliography {path.name} does not exist")
    keys = [row["id"] for row in json.loads(quarto("pandoc", str(path), "-t", "csljson"))]
    if path.suffix.lower() == ".bib":
        raw = [key for kind, key in ENTRY.findall(path.read_text(encoding="utf-8"))
               if kind.lower() not in ("comment", "string", "preamble")]
        return keys, sorted({k for k in raw if raw.count(k) > 1})
    return keys, sorted({k for k in keys if keys.count(k) > 1})


def check(path):
    tree = json.loads(quarto("pandoc", "-f", "markdown", "-t", "json", text=full_text(path)))
    found = []
    walk(tree["blocks"], found)
    walk({k: v for k, v in tree["meta"].items() if k != "references"}, found)  # abstract, nocite
    inline = [meta_text(row["c"].get("id")) for row in tree["meta"].get("references", {}).get("c", [])]
    defined, repeated, files = set(inline), {}, bibliographies(path)
    for bib in files:
        keys, twice = read_bibliography(bib)
        for key in {*twice, *(defined & set(keys))}:
            repeated.setdefault(key, []).append(bib.name)
        defined |= set(keys)
    everything = any(key == "*" for key, _ in found)
    used = {key for key, _ in found if key != "*" and (key in defined or not CROSSREF.match(key))}
    return {"file": str(path), "bibliographies": [str(b) for b in files], "citations": len(found),
            "cited": sorted(used & defined), "missing": sorted(used - defined),
            "double_brackets": sorted({k for k in double_brackets(tree["blocks"]) if k in used}),
            "repeated": repeated, "defined": sorted(defined), "nocite_all": everything,
            "references_to_figures_and_sections": sorted({k for k, _ in found if CROSSREF.match(k)} - defined)}


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--json", action="store_true")
    parser.add_argument("paths", nargs="+", type=Path)
    args = parser.parse_args()
    try:
        files = []
        for path in args.paths:
            path = path.resolve()
            if path.is_dir():
                files += documents(path)
            elif path.is_file():
                files.append(path)
            else:
                raise Problem(f"{path} does not exist")
        rows = [check(path) for path in files]
    except (Problem, OSError, KeyError, ValueError) as error:
        print(f"Could not check: {error}", file=sys.stderr)
        return 2
    cited = {key for row in rows for key in row["cited"]}
    uncited = sorted({key for row in rows for key in row["defined"]} - cited)
    if any(row["nocite_all"] for row in rows):
        uncited = []
    result = {"files": [{k: v for k, v in row.items() if k != "defined"} for row in rows], "uncited": uncited}
    if args.json:
        print(json.dumps(result, indent=2, ensure_ascii=False))
    else:
        for row in rows:
            print(f"{row['file']}: {row['citations']} citation marks and references")
            print(f"  bibliography: {', '.join(row['bibliographies']) or 'none'}")
            print(f"  missing: {', '.join(row['missing']) or 'none'}")
            print(f"  repeated: {', '.join(row['repeated']) or 'none'}")
            print(f"  not citations: {', '.join(row['references_to_figures_and_sections']) or 'none'}")
            if row["double_brackets"]:
                print(f"  prints double brackets, write [@key] and not (@key): {', '.join(row['double_brackets'])}")
        print(f"In the bibliography but not cited: {', '.join(uncited) or 'none'}")
    return 1 if any(row["missing"] or row["repeated"] for row in rows) else 0


if __name__ == "__main__":
    raise SystemExit(main())
