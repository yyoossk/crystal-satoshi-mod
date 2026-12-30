#!/bin/sh
# 動作確認のスクリプト（play/・tests/）は、作業場所を次の場所と決めて書いてある。
# 別の環境では、このスクリプトでその場所から作業場所（このフォルダの一つ上＝ソース一式の置き場所）へリンクを作る。
#   sh tools/setup_paths.sh            （このソース一式の場所へ）
#   sh tools/setup_paths.sh /home/claude/w
OLD=/tmp/claude-0/-home-claude/e85f874c-51bd-5d2c-9b1a-1d2b8ebf1451/scratchpad
ROOT=${1:-$(cd "$(dirname "$0")/.." && pwd)}
mkdir -p "$(dirname "$OLD")"
[ -e "$OLD" ] || ln -s "$ROOT" "$OLD"
ls -ld "$OLD"
