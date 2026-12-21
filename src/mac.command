#!/bin/sh
set -eu
base=$(CDPATH='' cd -P "$(dirname "$0")" && pwd)
sh "$base/install.sh" "$@"
if [ "$#" -eq 0 ]; then open "$HOME/Workspace"; fi
