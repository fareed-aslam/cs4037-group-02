#!/bin/bash
# Usage (AWS CloudShell): bash load-test.sh http://YOUR-ALB-DNS-NAME/
URL="$1"
[ -z "$URL" ] && { echo "Usage: bash load-test.sh http://ALB-DNS/"; exit 1; }
[ -x ./hey ] || { curl -fsSL -o hey https://hey-release.s3.us-east-2.amazonaws.com/hey_linux_amd64 && chmod +x hey; } || exit 1
{
  echo "LOAD START: $(date -u '+%Y-%m-%d %H:%M:%S UTC')"
  ./hey -z 12m -c 40 "$URL"
  echo "LOAD END:   $(date -u '+%Y-%m-%d %H:%M:%S UTC')"
} | tee load-test-result.txt
