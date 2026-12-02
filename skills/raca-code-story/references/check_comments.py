#!/usr/bin/env python3
"""Safety check for raca-code-story, Mode 2.

Proves that a commented copy differs from the original ONLY by added comment
lines, placed where they cannot change what the code or the document does.
It never runs the code. It reads the two files and compares them.

Usage:
  python3 -I check_comments.py ORIGINAL COMMENTED     check a commented copy
  python3 -I check_comments.py --list FILE            list the chunks of a .qmd/.Rmd

Exit code 0 = PASS, 1 = FAIL, 2 = this kind of file cannot be checked.
"""
import ast
import os
import re
import shutil
import subprocess
import sys
import tempfile

HASH = {"r", "python", "julia", "bash", "sh", "zsh"}        # languages whose comment marker is "#"
EXT_LANG = {".r": "r", ".py": "python", ".jl": "julia", ".sh": "bash",
            ".do": "stata", ".ado": "stata"}
DOC_EXT = {".qmd", ".rmd", ".rmarkdown"}
OPTION_LINE = re.compile(r"^\s*(#|//|--|%%|\*)\|")           # "#| eval: false" and friends
FENCE = re.compile(r"^([ \t>]*)(`{3,}|~{3,})(.*)$")
EXEC_INFO = re.compile(r"^\{([A-Za-z0-9_]+)(\s*[ ,].*)?\}$")  # {r}, {python}, {r label, echo=FALSE}
DELIMIT = re.compile(r"^\s*#d(?:e(?:l(?:i(?:m(?:it?)?)?)?)?)?\s*(;|cr)", re.I)


def read_lines(path):
    """Lines without the newline. A BOM or a '\\r' stays in the line, so it must match too."""
    with open(path, "rb") as f:
        data = f.read()
    try:
        text = data.decode("utf-8")
    except UnicodeDecodeError:
        text = data.decode("latin-1")           # old Stata files; still compared byte for byte
    lines = text.split("\n")
    if lines and lines[-1] == "":
        lines.pop()
    return lines


def label_lines(lines):
    """Split a .qmd/.Rmd. Returns (tags, chunks, plain).
    tags[k] is None for text (prose, YAML, fence lines, blocks that never run)
    or the chunk number for a body line of an executable chunk.
    A chunk that sits inside another fence counts as text: nothing may be added."""
    tags, chunks, plain = [], [], []
    fence = None                                 # (fence character, length, chunk number or None)
    for n, raw in enumerate(lines):
        m = FENCE.match(raw.rstrip("\r"))
        if fence is None:
            if m:
                info = m.group(3).strip()
                e = EXEC_INFO.match(info) if m.group(2)[0] == "`" else None
                if e:
                    chunks.append({"lang": e.group(1).lower(), "head": info, "open": n,
                                   "close": len(lines) - 1, "indent": len(m.group(1)), "body": []})
                    fence = (m.group(2)[0], len(m.group(2)), len(chunks) - 1)
                else:
                    plain.append((n, info))
                    fence = (m.group(2)[0], len(m.group(2)), None)
            tags.append(None)
        elif (m and m.group(2)[0] == fence[0] and len(m.group(2)) >= fence[1]
              and m.group(3).strip() == ""):
            if fence[2] is not None:
                chunks[fence[2]]["close"] = n
            fence = None
            tags.append(None)
        else:
            if fence[2] is not None:
                chunks[fence[2]]["body"].append(raw)
            tags.append(fence[2])
    return tags, chunks, plain


def is_comment(line, lang, semicolon_mode):
    s = line.rstrip("\r").strip()
    if s == "":
        return True
    if lang in HASH:
        # Only "# text" or a bare "#". This rejects "#|", "#'", "#+", "#!" and "# %%",
        # which Quarto, knitr, roxygen2, the shell or Jupyter read as instructions.
        return (s == "#" or s.startswith("# ")) and not s.startswith("# %%")
    if lang == "stata":
        one_line_block = s.startswith("/*") and s.endswith("*/") and s.count("*/") == 1
        if semicolon_mode:                       # after "#delimit ;" only /* ... */ is safe
            return one_line_block
        return s.startswith("//") or s.startswith("*") or one_line_block
    return False


def check_body(orig, new, lang, offset, bad, min_indent=0):
    """Every line of orig must be in new, in order and unchanged. Every extra
    line must be a comment or blank, and must sit in a safe place.
    offset = file line number of new[0], minus 1."""
    i, last, semi, added = 0, None, False, 0
    ascii_only = all(l.isascii() for l in orig)
    for j, line in enumerate(new):
        where = f"line {offset + j + 1}"
        if i < len(orig) and line == orig[i]:
            d = DELIMIT.match(line)
            if lang == "stata" and d:
                semi = d.group(1) == ";"
            last, i = line, i + 1
            continue
        added += 1
        show = line.strip()[:60]
        if not is_comment(line, lang, semi):
            if OPTION_LINE.match(line) or line.lstrip().startswith(("#", "//", "*", "/*")):
                bad.append(f"{where}: added line is not a plain {lang} comment: {show}")
                continue
            want = f" The original has: {orig[i].strip()[:60]}" if i < len(orig) else ""
            bad.append(f"{where}: this line is new or changed code: {show}.{want}")
            return added                     # stop here: later lines would only repeat the alarm
        if ascii_only and not line.isascii():
            bad.append(f"{where}: comment has a non-ASCII character (a star, an arrow, an accent) "
                       f"but the original file is plain ASCII: {show}")
        if line.strip() and len(line) - len(line.lstrip(" \t>")) < min_indent:
            bad.append(f"{where}: comment is indented less than its chunk: {show}")
        if i < len(orig) and OPTION_LINE.match(orig[i]):
            bad.append(f"{where}: added line sits above the option line "
                       f"'{orig[i].strip()[:30]}'. The options would stop working.")
        if last is not None and last.rstrip().endswith(("///", "\\")):
            bad.append(f"{where}: added line sits inside a command that continues "
                       f"from the line before")
        if i == 0 and orig and orig[0].startswith("#!"):
            bad.append(f"{where}: added line sits above the '#!' first line")
    if i < len(orig):
        bad.append(f"original line is missing or was changed: {orig[i].strip()[:60]}")
    return added


R_EXPR = ('f <- commandArgs(TRUE); '
          'p <- function(x) tryCatch(parse(x, keep.source = FALSE), error = function(e) NULL); '
          'a <- p(f[1]); b <- p(f[2]); '
          'cat(if (is.null(a)) "SKIP" else if (is.null(b)) "BROKEN" '
          'else if (identical(a, b)) "SAME" else "DIFF")')


def same_code(orig_code, new_code, lang):
    """Second lock: compare the parsed code, where comments do not exist.
    Catches a comment that landed inside a multi-line string.
    Returns (True, False or None if not possible, note). Parsing does not run code."""
    if lang == "python":
        try:
            a = ast.dump(ast.parse(orig_code))
        except SyntaxError:
            return None, "parse check skipped (original is not plain Python)"
        try:
            same = a == ast.dump(ast.parse(new_code))
            return same, "Python parse check passed" if same else "Python says the code is different"
        except SyntaxError as e:
            return False, f"the commented copy no longer parses ({e.msg}, line {e.lineno})"
    if lang == "r" and shutil.which("Rscript"):
        with tempfile.TemporaryDirectory() as d:
            pa, pb = os.path.join(d, "a.R"), os.path.join(d, "b.R")
            for p, code in ((pa, orig_code), (pb, new_code)):
                with open(p, "w", encoding="utf-8") as f:
                    f.write(code + "\n")
            out = subprocess.run(["Rscript", "--vanilla", "-e", R_EXPR, pa, pb],
                                 capture_output=True, text=True, timeout=120).stdout.strip()
        if out == "SAME":
            return True, "R parse check passed"
        if out == "SKIP":
            return None, "parse check skipped (original does not parse as R)"
        return False, "R says the code is different" if out == "DIFF" else "the copy no longer parses as R"
    return None, f"line check only (no parser for {lang} here)"


def check(orig_path, new_path):
    ext = os.path.splitext(orig_path)[1].lower()
    if ext == ".ipynb":
        print("CANNOT CHECK: .ipynb is JSON. Mode 2 is not offered for notebooks.")
        return 2
    if ext not in DOC_EXT and ext not in EXT_LANG:
        print(f"CANNOT CHECK: no comment rule for '{ext}' files. Add one to EXT_LANG first.")
        return 2
    orig, new, bad, notes, added = read_lines(orig_path), read_lines(new_path), [], [], 0
    crlf = sum(l.endswith("\r") for l in orig) * 2 > len(orig)
    if any(l.endswith("\r") != crlf for l in new):
        bad.append("line endings differ from the original (Windows vs Unix)")
    if ext in DOC_EXT:
        to, co, _ = label_lines(orig)
        tn, cn, _ = label_lines(new)
        text_o = [l for l, t in zip(orig, to) if t is None]
        text_n = [(k, l) for k, (l, t) in enumerate(zip(new, tn)) if t is None]
        for pos, (k, l) in enumerate(text_n):
            if pos >= len(text_o) or l != text_o[pos]:
                why = " A line that starts with '#' here turns into a heading or into prose." \
                    if l.lstrip().startswith("#") else ""
                bad.append(f"line {k + 1}: text outside the code chunks was added or changed: "
                           f"{l.strip()[:60]}.{why}")
                break
        else:
            if len(text_n) < len(text_o):
                bad.append("text outside the code chunks was removed")
        if not bad:
            for a, b in zip(co, cn):
                if a["lang"] in HASH or a["lang"] == "stata":
                    added += check_body(a["body"], b["body"], a["lang"], b["open"] + 1, bad, a["indent"])
                elif a["body"] != b["body"]:
                    bad.append(f"line {b['open'] + 1}: the {{{a['lang']}}} chunk was changed. "
                               f"Comments are not added to this language.")
        for lang in ("r", "python"):
            oc = "\n".join(l for c in co if c["lang"] == lang for l in c["body"])
            nc = "\n".join(l for c in cn if c["lang"] == lang for l in c["body"])
            if oc and not bad:
                ok, note = same_code(oc, nc, lang)
                notes.append(note)
                if ok is False:
                    bad.append(f"{lang} chunks: {note}. A comment may sit inside a multi-line string.")
    else:
        lang = EXT_LANG[ext]
        added = check_body(orig, new, lang, 0, bad)
        if not bad:
            ok, note = same_code("\n".join(orig), "\n".join(new), lang)
            notes.append(note)
            if ok is False:
                bad.append(f"{note}. A comment may sit inside a multi-line string.")
    if bad:
        print("FAIL:\n" + "\n".join("  " + b for b in bad[:12]))
        return 1
    print(f"PASS: {added} line(s) added, all comments or blank, all in safe places. "
          + "; ".join(notes))
    return 0


def list_chunks(path):
    """Print what a .qmd/.Rmd holds, with real line numbers. For the header line of the story."""
    lines = read_lines(path)
    tags, chunks, plain = label_lines(lines)
    if lines and lines[0].strip() == "---":
        end = next((k for k in range(1, len(lines)) if lines[k].strip() in ("---", "...")), None)
        if end:
            print(f"YAML header: lines 1-{end + 1}")
    for n, c in enumerate(chunks, 1):
        label = next((re.sub(r"^\s*#\|\s*label:\s*", "", l).strip() for l in c["body"]
                      if re.match(r"^\s*#\|\s*label:", l)), "")
        if not label:
            m = re.match(r"^\{[A-Za-z0-9_]+[ ,]+([A-Za-z0-9_.-]+)\s*(,.*)?\}$", c["head"])
            label = m.group(1) if m else ""
        off = (any(re.match(r"^\s*#\|\s*eval:\s*false\s*$", l, re.I) for l in c["body"])
               or re.search(r"eval\s*=\s*F(ALSE)?\b", c["head"]) is not None)
        kind = ("diagram, not code" if c["lang"] in ("mermaid", "dot")
                else "switched off (eval: false)" if off else "runs")
        print(f"chunk {n}: lines {c['open'] + 1}-{c['close'] + 1}  {{{c['lang']}}}  "
              f"{label or '(no label)'}  {kind}")
    for n, info in plain:
        print(f"plain block, never runs: starts line {n + 1}  {info or '(no language)'}")
    for k, (line, tag) in enumerate(zip(lines, tags)):
        if tag is None and re.search(r"\{\{<\s*include\s+", line):
            print(f"include: line {k + 1}  {line.strip()}")
        if tag is not None and re.search(r"child\s*[:=]|^\s*source\(", line):
            print(f"pulls in another file: line {k + 1}  {line.strip()[:60]}")
    inline = sum(len(re.findall(r"(?<!`)`(?:r |\{[a-z]+\} )[^`]+`(?!`)", l))
                 for l, t in zip(lines, tags) if t is None)
    print(f"inline code expressions in the prose: {inline}")
    return 0


if __name__ == "__main__":
    args = sys.argv[1:]
    if len(args) == 2 and args[0] == "--list":
        sys.exit(list_chunks(args[1]))
    if len(args) != 2:
        print(__doc__)
        sys.exit(2)
    sys.exit(check(args[0], args[1]))
