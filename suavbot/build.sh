#!/usr/bin/env bash
# Genera suavbot/index.html (página independiente) a partir de src/suavbot.html.
set -euo pipefail
cd "$(dirname "$0")"
{
  printf '<!doctype html>\n<html lang="es">\n<head>\n<meta charset="utf-8">\n<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">\n'
  printf '<style>html{color-scheme:light}body{margin:0}[hidden]{display:none!important}img{max-width:100%%}</style>\n</head>\n<body>\n'
  cat src/suavbot.html
  printf '\n</body>\n</html>\n'
} > index.html
echo "index.html generado"
