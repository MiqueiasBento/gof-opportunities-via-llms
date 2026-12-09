#!/usr/bin/env bash
set -euo pipefail
cd -- "$(dirname -- "$0")"
mkdir -p build
if command -v latexmk >/dev/null 2>&1; then
  latexmk -xelatex -interaction=nonstopmode -halt-on-error -outdir=build artigo.tex
elif command -v tectonic >/dev/null 2>&1; then
  tectonic --keep-logs --keep-intermediates --outdir build artigo.tex
else
  echo 'Instale latexmk com XeLaTeX ou Tectonic; no Overleaf selecione XeLaTeX.' >&2
  exit 1
fi
cp build/artigo.pdf artigo.pdf
