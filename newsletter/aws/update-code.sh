#!/usr/bin/env bash
# Uploads the repository's newsletter/lambda code to ONE function and nothing else: no CloudFormation, no
# settings, no permissions. Use it when only the code changed. Run in AWS CloudShell:
#
#   rm -rf m3 && git clone -q --depth 15 https://github.com/schivinski/schivinski.github.io m3 && bash m3/newsletter/aws/update-code.sh signup
#
# Argument: signup (handler.py) or sender (sender.py). Before uploading it compares the code that is running now
# with the repository's version just before that file's latest change, so only that change goes live. If the
# running code is something else it stops (FORCE=1 uploads anyway). Safe to run again: it then says nothing to do.
set -euo pipefail

REGION="${AWS_REGION_OVERRIDE:-ap-southeast-2}"
export AWS_DEFAULT_REGION="$REGION" AWS_PAGER=""
WHICH="${1:-signup}"
case "$WHICH" in
  signup) FILE=handler.py ;;
  sender) FILE=sender.py ;;
  *) echo "usage: update-code.sh signup|sender"; exit 64 ;;
esac
FN="marketing-in-3-$WHICH"
HERE="$(cd "$(dirname "$0")" && pwd)"
SRC="$HERE/../lambda"
ROOT="$(git -C "$HERE" rev-parse --show-toplevel)"      # git paths below are relative to the repository root
TMP="$(mktemp -d)"

aws sts get-caller-identity --query Account --output text >/dev/null
echo "== $FN in $REGION =="
curl -s -o "$TMP/cur.zip" "$(aws lambda get-function --function-name "$FN" --query Code.Location --output text)"
mkdir "$TMP/cur" && python3 -m zipfile -e "$TMP/cur.zip" "$TMP/cur"

if cmp -s "$TMP/cur/$FILE" "$SRC/$FILE"; then
  echo "RUNNING CODE: already the same as the repository. Nothing to do."
  exit 0
fi
LAST="$(git -C "$ROOT" log --format=%H -n 1 -- "newsletter/lambda/$FILE")"
if [ -n "$LAST" ] && git -C "$ROOT" show "$LAST~1:newsletter/lambda/$FILE" 2>/dev/null | cmp -s - "$TMP/cur/$FILE"; then
  echo "RUNNING CODE: matches the repository before its latest change (${LAST:0:7}). Only that change goes live."
else
  echo "RUNNING CODE: is NOT the repository's previous version of $FILE."
  if [ "${FORCE:-0}" != 1 ]; then
    echo "STOPPED, nothing uploaded. Compare first; FORCE=1 uploads anyway."
    exit 2
  fi
fi

( cd "$SRC" && python3 -m zipfile -c "$TMP/fn.zip" handler.py sender.py )
aws lambda update-function-code --function-name "$FN" --zip-file "fileb://$TMP/fn.zip" \
  --query '[FunctionName,LastModified]' --output text
aws lambda wait function-updated --function-name "$FN"
rm -rf "$TMP"
echo "DONE: $FN now runs the repository's code."
