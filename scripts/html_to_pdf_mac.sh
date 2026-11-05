#!/usr/bin/env bash
# Convert the Clinical Summary HTML → PDF using Chrome headless on macOS
# (ไม่ต้องลงอะไรเพิ่ม เพราะ Chrome/Edge มีอยู่แล้วบน Mac)

set -e

HTML="$(cd "$(dirname "$0")/../docs/export" && pwd)/DoggyWell_Clinical_Summary.html"
OUT="$(cd "$(dirname "$0")/../docs/export" && pwd)/DoggyWell_Clinical_Summary.pdf"

# หา Chrome
CHROME=""
for p in \
  "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome" \
  "/Applications/Microsoft Edge.app/Contents/MacOS/Microsoft Edge" \
  "/Applications/Brave Browser.app/Contents/MacOS/Brave Browser"
do
  if [ -x "$p" ]; then CHROME="$p"; break; fi
done

if [ -z "$CHROME" ]; then
  echo "❌ ไม่พบ Chrome / Edge / Brave — เปิดไฟล์ HTML ใน browser แล้วกด Cmd+P → Save as PDF แทน"
  echo "   HTML file: $HTML"
  exit 1
fi

echo "📄 Converting with: $CHROME"
"$CHROME" \
  --headless \
  --disable-gpu \
  --no-pdf-header-footer \
  --print-to-pdf="$OUT" \
  "file://$HTML"

echo "✅ Saved: $OUT"
