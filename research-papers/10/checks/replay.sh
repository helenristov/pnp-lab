#!/bin/sh
set -eu
cd "$(dirname "$0")"
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
g++ -O3 -std=c++20 -march=native extended.cpp -o "$tmp/ext"
for n in 8 9 10 11 12; do
 "$tmp/ext" "$n" >"$tmp/$n.txt"
 diff -u "$n.txt" "$tmp/$n.txt"
done
echo "Connected census PASS"
g++ -O3 -std=c++20 -march=native census.cpp -o "$tmp/anchor"
"$tmp/anchor" >"$tmp/anchor.txt"
diff -u census.txt "$tmp/anchor.txt"
echo "Nine-variable anchored census PASS"
