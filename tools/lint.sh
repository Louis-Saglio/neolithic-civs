#!/bin/sh
# Every code-quality gate of the repository; exits non-zero if one fails.
#   JavaScript: ESLint with 0 A.D.'s configuration (npm install once).
#   Python: ruff (lint and format).  Shell: shellcheck.
#   Assets: every cursor and icon the mod's resources and templates need.
set -u
repo=$(cd "$(dirname "$0")/.." && pwd)
cd "$repo" || exit 1
status=0
npx --no-install eslint --max-warnings 0 --no-error-on-unmatched-pattern mod tools || status=1
ruff check tools || status=1
ruff format --check tools || status=1
shellcheck tools/*.sh || status=1
python3 tools/check_assets.py || status=1
[ "$status" -eq 0 ] && echo "lint: all checks passed"
exit "$status"
