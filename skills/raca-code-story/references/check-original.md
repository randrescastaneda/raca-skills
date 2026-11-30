# Safety check for Mode 2

Goal: prove the agent only added comment lines and did not change the code.
It works for any language, because it does not parse code. It only compares
lines.

The commented file passes if both are true:

1. Every line of the original is still there, in the same order, unchanged.
   The commented file only has extra lines inserted between them.
2. Every inserted line is blank or starts with the language's line-comment
   marker (`#` for R and Python, `*` or `//` for Stata, `//` for many others,
   `--` for SQL and Lua, `%` for MATLAB and LaTeX).

Run it with Python, passing the original, the commented file, and the marker.
`-I` keeps Python from loading code from the current folder.

```bash
python3 -I - ORIGINAL COMMENTED MARKER <<'EOF'
import sys, difflib
orig = open(sys.argv[1], encoding="utf-8").read().splitlines()
new = open(sys.argv[2], encoding="utf-8").read().splitlines()
marker = sys.argv[3]
bad = []
for tag, i1, i2, j1, j2 in difflib.SequenceMatcher(None, orig, new, autojunk=False).get_opcodes():
    if tag == "equal":
        continue
    if tag != "insert":
        bad.append(f"code changed: original lines {i1+1}-{i2}")
        continue
    for k in range(j1, j2):
        s = new[k].strip()
        if s and not s.startswith(marker):
            bad.append(f"inserted line {k+1} is not a comment: {new[k][:60]}")
print("PASS: only comments were added" if not bad else "FAIL:\n" + "\n".join(bad))
sys.exit(1 if bad else 0)
EOF
```

If it prints FAIL, fix the commented version (not the original) and run it
again. For Stata block comments `/* ... */`, write one `*` or `//` line per
comment line instead, so every inserted line starts with the marker.
