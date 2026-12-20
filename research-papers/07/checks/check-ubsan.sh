#!/bin/sh
# Optional repeat of the same checks using GCC's UndefinedBehaviorSanitizer.
# Run in the kit directory with an absolute path to the Paper 06 bundle.
set -eu
here=$(pwd)
test -f "$here/check.py"
test -f "$1"
case "$1" in /*) archive=$1 ;; *) archive=$here/$1 ;; esac
compiler=$(command -v g++)
temp=$(mktemp -d)
trap 'rm -rf "$temp"' EXIT
cat > "$temp/g++" << 'SH'
#!/bin/sh
exec "$REAL_CXX" "$@" -fsanitize=undefined -fno-sanitize-recover=undefined
SH
chmod +x "$temp/g++"
export REAL_CXX="$compiler"
export PATH="$temp:$PATH"
export CXX="$temp/g++"
mkdir -p sanitized
cd sanitized
python3 -IBS "$here/check.py" "$archive"
cmp observations.csv ../observations.csv
cmp summary.json ../summary.json
echo "The instrumented and ordinary runs agree on every recorded field."
