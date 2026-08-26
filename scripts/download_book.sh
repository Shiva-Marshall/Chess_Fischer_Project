#!/usr/bin/env bash
set -euo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
BOOK_DIR="${ROOT_DIR}/books"
BOOK_PATH="${BOOK_DIR}/humanfish.bin"
URL="https://raw.githubusercontent.com/michaeldv/donna_opening_books/master/gm2001.bin"

mkdir -p "${BOOK_DIR}"

if [[ -s "${BOOK_PATH}" ]]; then
    echo "Book already exists: ${BOOK_PATH}"
    exit 0
fi

tmp="$(mktemp "${BOOK_DIR}/humanfish.bin.XXXXXX")"
trap 'rm -f "${tmp}"' EXIT

if command -v curl >/dev/null 2>&1; then
    curl -L --fail --retry 3 --connect-timeout 20 "${URL}" -o "${tmp}"
elif command -v wget >/dev/null 2>&1; then
    wget -O "${tmp}" "${URL}"
else
    echo "Neither curl nor wget is available." >&2
    exit 1
fi

if [[ ! -s "${tmp}" ]]; then
    echo "Downloaded book is empty." >&2
    exit 1
fi

mv "${tmp}" "${BOOK_PATH}"
trap - EXIT

echo "Downloaded ${BOOK_PATH}"
