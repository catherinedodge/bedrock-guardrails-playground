#!/usr/bin/env bash
set -euo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")"/../.. && pwd)"
CFN_DIR="$ROOT_DIR/cfn"
PIPELINE_TMPL="$ROOT_DIR/cicd/pipeline.yaml"

echo "[validate] Using CFN dir: $CFN_DIR"

if ! command -v cfn-lint >/dev/null 2>&1; then
  echo "[validate] cfn-lint not found. Install with: pip install cfn-lint" >&2
  exit 1
fi

echo "[validate] Running cfn-lint..."
cfn-lint "$CFN_DIR"/*.yaml "$PIPELINE_TMPL"

if command -v aws >/dev/null 2>&1; then
  echo "[validate] aws cli found, validating master template with CloudFormation..."
  aws cloudformation validate-template \
    --template-body file://"$CFN_DIR"/master.yaml | cat
else
  echo "[validate] aws cli not found, skipping aws cloudformation validate-template"
fi

echo "VALIDATION_OK"

