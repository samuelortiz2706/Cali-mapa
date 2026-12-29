#!/bin/bash
# Compila el juego fuera de Google Drive (node_modules no sincroniza bien) y deja un solo dist/index.html
set -e; cd "$(dirname "$0")"; B="$HOME/cali-build"; export PATH="$PATH:/c/Program Files/nodejs"
mkdir -p "$B/juego"; cp -ru index.html vite.config.js tsconfig.json src "$B/juego/"; cd "$B/juego"
[ -z "$SIN_TIPOS" ] && ../node_modules/.bin/tsc -p . || true
../node_modules/.bin/vite build --logLevel warn; cd - >/dev/null; mkdir -p ../dist; cp "$B/dist/index.html" ../dist/index.html; ls -la ../dist/index.html
