# Bedrock Guardrails Infrastructure (Dev / us-west-2)

## Naming Convention

- Resources use the prefix pattern `bedrock-gr-{env}-{region}`.
- Example for this project: `bedrock-gr-dev-usw2`.

## Deployment Overview

- Master template: `cfn/master.yaml` orchestrates nested stacks:
  - `cfn/kms.yaml`: KMS CMK and key policy
  - `cfn/iam.yaml`: Admin/runtime IAM roles and policies
  - `cfn/guardrails.yaml`: Amazon Bedrock Guardrail resources and versions
  - `cfn/observability.yaml`: CloudTrail, CloudWatch Log Groups, metrics, alarms

## Parameters (key)

- `Environment`: defaults to `dev`
- `RegionOverride`: defaults to `us-west-2`
- `GuardrailNamePrefix`: defaults to `bedrock-gr-dev-usw2`
- `SafetyThresholdPreset`: `low|balanced|high` (default `balanced`)
- `EnablePIIRedaction`: `true|false` (default `true`)
- `AllowedModelId`: foundation model for runtime (default `anthropic.claude-3-haiku-20240307-v1:0`)
- Deny/Block lists (optional; per-item parameters): `DeniedTopic{1..3}`, `BlockedWord{1..3}`, `BlockedRegexName{1..3}`, `BlockedRegexPattern{1..3}`
- Alarm thresholds: `AlarmBlockRateThreshold`, `AlarmPIIDetectionsThreshold`, `AlarmInjectionDetectionsThreshold`

## Region Map

- Short code mapping in `master.yaml` under `Mappings.RegionMap`:
  - `us-west-2` -> `usw2`

## Deploy

### Option A: Pipeline (recommended for dev)

1) Deploy the pipeline stack (creates S3 artifact bucket, roles, CodeBuild/CodePipeline):

```bash
aws cloudformation deploy \
  --stack-name bedrock-gr-dev-pipeline \
  --template-file cicd/pipeline.yaml \
  --capabilities CAPABILITY_NAMED_IAM \
  --parameter-overrides Environment=dev RepositoryName=<your-codecommit-repo> BranchName=main
```

2) Push this repo to the configured CodeCommit repository; the pipeline will:
- Run `cfn-lint` (and optional `cfn-nag` if `RUN_CFN_NAG=true` in the build env)
- Create a CloudFormation change set for `cfn/master.yaml`
- Pause for manual approval, then execute

### Option B: Manual change set (one-off)

1) Create a change set referencing the repo parameters file:

```bash
aws cloudformation create-change-set \
  --stack-name bedrock-gr-dev-master \
  --change-set-name bedrock-gr-change-set \
  --change-set-type CREATE \
  --template-body file://cfn/master.yaml \
  --capabilities CAPABILITY_NAMED_IAM \
  --parameters file://parameter-overrides.json

aws cloudformation execute-change-set \
  --stack-name bedrock-gr-dev-master \
  --change-set-name bedrock-gr-change-set
```

2) Fetch outputs for guardrail identifier/version and role ARNs:

```bash
aws cloudformation describe-stacks --stack-name bedrock-gr-dev-master \
  --query 'Stacks[0].Outputs'
```

## Test

### Lambda sample (invoke model with guardrail)

- File: `examples/lambda-test-invoke/handler.py`
- Set environment variables `GUARDRAIL_IDENTIFIER`, `GUARDRAIL_VERSION`, and `MODEL_ID` on the function (if deployed), then create a test event:

```json
{ "prompt": "Explain the project safely." }
```

The function prints simple markers like `GUARDRAIL_BLOCK=false` for metric filters.

### Postman sample

- Import `examples/postman/collection.json` and set variables:
  - `API_GATEWAY_URL` (your deployed endpoint)
  - `GUARDRAIL_IDENTIFIER`, `GUARDRAIL_VERSION`

## Observability

- CloudTrail captures API activity; logs stored in an encrypted S3 bucket
- CloudWatch Log Groups with 30-day retention for guardrails app and Lambda invoke
- Metric filters and alarms for block counts, PII detections, and injection detections
- Dashboard: `bedrock-gr-{env}-{region}-dashboard`

## Cleanup

Delete the master stack (and the pipeline stack if used). S3 artifact/trail buckets may require manual emptying before stack deletion succeeds.

## Next Steps

- See `tasks/tasks-0001-prd-bedrock-guardrails-owasp-llm-top-10.md` for implementation tasks.
- Provide overrides via a parameters file (see `parameter-overrides.json` example).
