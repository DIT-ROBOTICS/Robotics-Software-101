#!/usr/bin/env bash
# publish-code.sh: refresh the clean `main` branch from the authoring branch (`gh-pages`).
#
# The repo has two branches:
#   gh-pages  everything: the website GitHub Pages serves, the notes, and the course code.
#             Author here.
#   main      what members clone: tools/main-README*.md as README*.md (English, 中文), docker/,
#             .gitignore, and
#             every <course>/code/ folder, at the same paths as on gh-pages so the worksheets'
#             commands work unchanged. Never edit main by hand.
#
# Usage, from anywhere in the repo, after committing on gh-pages:
#   tools/publish-code.sh            make a new main commit if the code changed
#   git push origin gh-pages main    publish both
set -euo pipefail
cd "$(git rev-parse --show-toplevel)"

SRC=gh-pages
DST=main
# folders that hold a code/ folder but are not courses for members
SKIP='^(ros2-basics|_template)$'

git rev-parse --verify -q "$SRC" >/dev/null || { echo "no branch $SRC" >&2; exit 1; }

courses=$(git ls-tree -d --name-only "$SRC" | grep -Ev "$SKIP" | while read -r d; do
  if [ -n "$(git ls-tree -d --name-only "$SRC" -- "$d/code")" ]; then echo "$d/code"; fi; done)

idx=$(mktemp); trap 'rm -f "$idx"' EXIT; rm -f "$idx"
export GIT_INDEX_FILE=$idx
git read-tree --empty
# shellcheck disable=SC2086
git ls-tree -r "$SRC" -- docker .gitignore $courses | git update-index --index-info
git ls-tree "$SRC" -- tools/main-README.md tools/main-README.zh-TW.md | sed 's|\ttools/main-README|\tREADME|' | git update-index --index-info
tree=$(git write-tree)
unset GIT_INDEX_FILE

parent=$(git rev-parse -q --verify "$DST" || true)
if [ -n "$parent" ] && [ "$(git rev-parse "$parent^{tree}")" = "$tree" ]; then
  echo "$DST is already up to date"; exit 0
fi
msg="Course code from $SRC $(git rev-parse --short "$SRC")"
commit=$(git commit-tree "$tree" ${parent:+-p "$parent"} -m "$msg")
git update-ref "refs/heads/$DST" "$commit"
echo "$DST -> $(git rev-parse --short "$commit"): $msg"
echo "contents:"; git ls-tree --name-only "$DST" | sed 's/^/  /'
