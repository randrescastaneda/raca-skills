#!/usr/bin/env bash
set -eu
cp -R "$(dirname "$0")/files/." .
git init -q .
git add -A
git -c user.name=Test -c user.email=test@example.com commit -qm "Project as it stands"
