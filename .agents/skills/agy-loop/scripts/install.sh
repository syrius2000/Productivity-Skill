#!/bin/bash
# agy-loop を ~/.local/ の下に入れる。見るだけなら --dry-run
exec /usr/bin/python3 -I "$(cd "$(dirname "$0")" && pwd)/agy-loop" install "$@"
