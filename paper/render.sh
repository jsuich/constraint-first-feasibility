#!/bin/bash
# Render the whitepaper draft to standalone HTML (figures embedded).
cd "$(dirname "$0")"
out="${1:-/tmp/whitepaper-draft.html}"
pandoc constraint-first-feasibility-whitepaper.md -o "$out" \
  --standalone --embed-resources -H paper-style.html
echo "rendered: $out"
