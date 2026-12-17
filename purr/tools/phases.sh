#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")/.."
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
g++ -O3 -std=c++17 tools/phases.cpp -o "$tmp/phases"
for k in a b c d;do
 { printf "registerHD('motion_%s','data:image/webp;base64," "$k"
   cut -d, -f3 "ember/hd_$k.js" | cut -d"'" -f1 | base64 -d | convert webp:- -resize 768x384! -depth 8 rgba:- | "$tmp/phases" | convert -size 768x1152 -depth 8 rgba:- -quality 76 webp:- | base64 -w0
   printf "');\n"
 } > "ember/hd_motion_$k.js"
done
