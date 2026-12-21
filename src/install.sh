#!/bin/sh
set -eu
umask 077
base=$(CDPATH='' cd -P "$(dirname "$0")" && pwd)
archive="$base/Workspace.zip"
if [ "$#" -gt 1 ]; then echo 'Usage: sh install.sh [new_folder]' >&2; exit 2; fi
dest=${1:-"$HOME/Workspace"}
case "$dest" in /*) ;; *) dest="$PWD/$dest" ;; esac
if [ -e "$dest" ] || [ -L "$dest" ]; then
    echo "Already exists. No changes: $dest" >&2
    exit 1
fi
if command -v sha256sum >/dev/null 2>&1; then
    sum=$(sha256sum < "$archive")
elif command -v shasum >/dev/null 2>&1; then
    sum=$(shasum -a 256 < "$archive")
elif command -v openssl >/dev/null 2>&1; then
    sum=$(openssl dgst -sha256 < "$archive")
    sum=${sum##* }
else
    echo 'No SHA-256 tool. Extract Workspace.zip manually to a new folder.' >&2
    exit 1
fi
if [ "${sum%% *}" != "__SHA__" ]; then echo 'Archive checksum mismatch.' >&2; exit 1; fi
if command -v unzip >/dev/null 2>&1; then method=unzip
elif command -v ditto >/dev/null 2>&1; then method=ditto
elif command -v python3 >/dev/null 2>&1; then method=python3
elif command -v bsdtar >/dev/null 2>&1; then method=bsdtar
else echo 'Extract Workspace.zip manually to a new folder.' >&2; exit 1; fi
mkdir -p "$(dirname "$dest")"
mkdir "$dest"
case "$method" in
  unzip) unzip -nq "$archive" -d "$dest" ;;
  ditto) ditto -x -k "$archive" "$dest" ;;
  python3) python3 -I -m zipfile -e "$archive" "$dest" ;;
  bsdtar) bsdtar -xf "$archive" -C "$dest" ;;
esac
while IFS= read -r entry; do
    if [ ! -e "$dest/$entry" ]; then echo "Missing: $entry" >&2; exit 1; fi
done < "$dest/.ai/system/required.txt"
printf 'Ready: %s\nOpen this folder in your AI editor. Start with 00_HOME.md.\n' "$dest"
