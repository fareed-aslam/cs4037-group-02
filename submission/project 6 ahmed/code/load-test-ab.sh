#!/bin/bash
# Load test actually used (AWS CloudShell, us-east-1).
# hey could not be downloaded (HTTP 403 from its S3 link), so we used Apache Bench instead.
# Usage: bash load-test-ab.sh http://YOUR-ALB-DNS-NAME/
URL="$1"
[ -z "$URL" ] && { echo "Usage: bash load-test-ab.sh http://ALB-DNS/"; exit 1; }
command -v ab >/dev/null || sudo dnf install -y httpd-tools
{
  echo "LOAD START: $(date -u '+%Y-%m-%d %H:%M:%S UTC')"
  ab -r -t 720 -n 1000000 -c 40 "$URL"
  echo "LOAD END:   $(date -u '+%Y-%m-%d %H:%M:%S UTC')"
} | tee load-test-result.txt
