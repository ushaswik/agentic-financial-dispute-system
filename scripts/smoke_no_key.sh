#!/usr/bin/env bash
set -euo pipefail

set +e
python3 -m agentic_system.cli "smoke test" >/dev/null 2>&1
code="$?"
set -e

if [[ "$code" -ne 2 ]]; then
  echo "Expected exit code 2 when OPENAI_API_KEY is missing, got $code" >&2
  exit 1
fi

echo "OK: missing OPENAI_API_KEY handled correctly"
