#!/bin/sh
# Collects the public website into dist/ for Cloudflare. Source files (src/, media/) and
# the phone preview copy are left out, so they are never published.
set -e
cd "$(dirname "$0")/.."
rm -rf dist
mkdir -p dist
for f in *.html; do [ "$f" = "index-preview.html" ] || cp "$f" dist/; done
cp -r assets frames frames-m dist/
cp robots.txt sitemap.xml _headers dist/
echo "dist/ ready: $(find dist -type f | wc -l) files"
