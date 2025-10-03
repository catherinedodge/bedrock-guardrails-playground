## Relevant Files

- `cfn/master.yaml` - Root template orchestrating nested stacks (IAM, KMS, Guardrails, Observability).
- `cfn/iam.yaml` - IAM roles and policies for admin/runtime and pipeline.
- `cfn/kms.yaml` - Customer-managed KMS key and key policy.
- `cfn/guardrails.yaml` - `AWS::Bedrock::Guardrail` and `AWS::Bedrock::GuardrailVersion` resources with parameters.
- `cfn/observability.yaml` - CloudTrail, CloudWatch log groups, metrics, alarms.
- `cicd/pipeline.yaml` - CodePipeline + CodeBuild definitions to lint/validate/deploy CFN.
- `examples/lambda-test-invoke/handler.py` - Sample Lambda to invoke Bedrock with guardrailIdentifier/version.
- `README.md` - Deployment instructions and test steps.
 - `tests/cfn/validate.sh` - Script to run cfn-lint and basic validation.
 - `examples/postman/collection.json` - Example API Gateway invocation collection (optional).

### Notes

- Create directories if they do not exist.
- Use `cfn-lint` and optionally `cfn-nag` in CodeBuild for validation.

## Tasks

- [ ] 1.0 Define CFN stack structure and parameters
  - [x] 1.1 Create `cfn/master.yaml` with nested stack resources and outputs
  - [x] 1.2 Define shared `Parameters` (env, region, name prefix, thresholds)
  - [x] 1.3 Define `Mappings`/`Conditions` for `dev` and `us-west-2`
  - [x] 1.4 Document naming convention `bedrock-gr-{env}-{region}` in `README.md`
  - [x] 1.5 Add example `parameter-overrides.json`

- [ ] 2.0 Implement IAM and KMS stacks
  - [x] 2.1 Create `cfn/kms.yaml` with CMK, aliases, key policy (least privilege)
  - [x] 2.2 Create `cfn/iam.yaml` with admin role (guardrail mgmt) and runtime role (invoke only)
  - [x] 2.3 Scope permissions to allowed Bedrock models and stack resources
  - [ ] 2.4 Output ARNs needed by other stacks and pipeline

- [ ] 3.0 Implement Bedrock Guardrails stack with defaults and versioning
  - [x] 3.1 Create `cfn/guardrails.yaml` with `AWS::Bedrock::Guardrail`
  - [x] 3.2 Add `AWS::Bedrock::GuardrailVersion` to publish immutable version
  - [x] 3.3 Parameterize safety categories, PII redaction, deny-topics, blocklists
  - [x] 3.4 Expose `GuardrailIdentifier` and `GuardrailVersion` outputs
  - [x] 3.5 Add example defaults per PRD (balanced thresholds, empty lists)

- [ ] 4.0 Implement Observability (CloudTrail, CloudWatch logs/metrics/alarms)
  - [x] 4.1 Create `cfn/observability.yaml` with CloudTrail in `us-west-2`
  - [x] 4.2 Create log groups; set retention (e.g., 30 days) for `dev`
  - [x] 4.3 Define metric filters for block rate, PII detections, injections
  - [x] 4.4 Define alarms with parameterized thresholds
  - [x] 4.5 Wire outputs for dashboards (optional)

- [ ] 5.0 Implement CI/CD pipeline (CodePipeline + CodeBuild)
  - [x] 5.1 Create `cicd/pipeline.yaml` with Source, Build, and Deploy stages
  - [x] 5.2 Configure CodeBuild to run `cfn-lint` and optional `cfn-nag`
  - [x] 5.3 Parameterize env/region and stack parameters via buildspec
  - [x] 5.4 Add artifacts and change set approvals for deploys
  - [x] 5.5 Provide IAM for pipeline minimal privileges

- [ ] 6.0 Provide runtime invocation sample and documentation
  - [x] 6.1 Add `examples/lambda-test-invoke/handler.py` showing `InvokeModel` with guardrail params
  - [x] 6.2 Provide sample API Gateway integration or Postman collection
  - [x] 6.3 Write `README.md` covering deploy, parameters, and test steps
  - [x] 6.4 Add `tests/cfn/validate.sh` to run validations locally
  - [x] 6.5 Provide documentation that identifies which Bedrock guardrail maps to which of the OWASP Top Ten

