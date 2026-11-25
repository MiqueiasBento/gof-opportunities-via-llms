#!/usr/bin/env bash
set -euo pipefail
cd -- "$(dirname -- "$0")"
compilacao_dir=$(mktemp -d)
trap 'rm -rf -- "$compilacao_dir"' EXIT
for fonte in cenarios/C*.java; do
    classe=$(basename -- "$fonte" .java)
    mkdir -p -- "$compilacao_dir/$classe"
    javac --release 11 -Xlint:all -Werror -encoding UTF-8 -d "$compilacao_dir/$classe" "$fonte"
    echo "$classe: compilado isoladamente; execução de demonstração:"
    java -cp "$compilacao_dir/$classe" "$classe"
done
