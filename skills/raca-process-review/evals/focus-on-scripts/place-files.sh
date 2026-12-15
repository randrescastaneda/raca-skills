#!/usr/bin/env bash
# Same project as planted-waste-and-traps, reviewed with a focus.
set -eu
cp -R "$(dirname "$0")/../planted-waste-and-traps/files/." .
git init -q .
git add -A
git -c user.name=Test -c user.email=test@example.com commit -qm "Project as it stands"
