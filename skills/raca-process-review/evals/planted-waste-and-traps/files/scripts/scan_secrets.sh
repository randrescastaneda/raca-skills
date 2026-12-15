#!/usr/bin/env bash
# Stops a commit that contains a key or a password.
if git diff --cached | grep -nE '(api[_-]?key|password|token)[[:space:]]*[:=]'; then
  echo "Possible secret found. Remove it before committing."
  exit 1
fi
