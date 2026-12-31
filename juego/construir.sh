#!/bin/bash
# Compila el juego y deja un solo dist/index.html. Todo queda dentro del proyecto: los paquetes van en node_modules (npm install)
set -e; cd "$(dirname "$0")"; export PATH="$PATH:/c/Program Files/nodejs"; M=../node_modules
[ -z "$SIN_TIPOS" ] && node $M/typescript/bin/tsc -p . || true
node $M/vite/bin/vite.js build --logLevel warn; ls -la ../dist/index.html
