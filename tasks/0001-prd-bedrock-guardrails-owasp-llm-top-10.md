## Introduction / Overview

This PRD describes a set of AWS CloudFormation (CFN) templates to provision Amazon Bedrock Guardrails and supporting infrastructure that implement controls aligned to the OWASP Top 10 for Large Language Model (LLM) Applications (2023). The focus is infrastructure-as-code (IaC) that enables consistent, auditable, and testable configuration of guardrails and supporting security/observability components.

Scope is limited to AWS infrastructure (CloudFormation, IAM, KMS, logging/monitoring, CI/CD). No application-side changes are in scope. The target footprint is a single AWS account, region `us-west-2`, environment `dev` only.

## Goals

- Establish reproducible Bedrock Guardrails via CFN with sensible default protections.
- Provide least-privilege IAM separation between guardrail administration and runtime invocation.
- Encrypt at rest with KMS; enable CloudTrail and CloudWatch visibility for auditing and alerting.
- Provide a modular CFN stack layout and a CodePipeline for automated deployment.
- Map each OWASP LLM Top 10 (2023) risk to implemented controls and note residual risks.

## User Stories

- As a platform engineer, I can deploy Bedrock Guardrails and related IAM/KMS/logging with a single pipeline to `us-west-2` for `dev`.
- As a security engineer, I can review centralized logs and metrics for guardrail evaluations, block rates, and PII detections, with alarms on thresholds.
- As an application developer, I can invoke Bedrock models through an API path (Lambda → API Gateway → Bedrock) using a `guardrailIdentifier`/`version` without managing the guardrail lifecycle myself.
- As a compliance analyst, I can trace how each OWASP LLM Top 10 risk is addressed by infrastructure controls and understand residual risks.

## Functional Requirements

1. CloudFormation MUST deploy Amazon Bedrock Guardrails with default-safe settings:
   - Safety categories enabled with balanced thresholds (Harassment, Hate, Sexual, Violence, Self-harm).
   - Prompt injection/jailbreak protections enabled (default settings).
   - PII detection enabled with default redaction.
   - Word/regex blocklists supported via parameterized inputs (empty by default in `dev`).
   - Denied topics supported via parameterized inputs (empty by default in `dev`).
2. Guardrail versions MUST be managed immutably:
   - Use `AWS::Bedrock::Guardrail` and `AWS::Bedrock::GuardrailVersion` to publish versions.
   - CFN parameters MUST allow selecting which published version to use at runtime.
3. IAM MUST implement least-privilege separation:
   - An administration role permitted to create/update/delete guardrails and versions.
   - A runtime invocation role permitted only to invoke models with the designated guardrail.
4. All at-rest artifacts MUST be encrypted with KMS CMKs:
   - Create a customer-managed `AWS::KMS::Key` with key policy granting least privilege to pipeline/roles.
5. Observability MUST be enabled:
   - CloudTrail configured to capture Bedrock API calls (management/data events where applicable).
   - CloudWatch Logs groups created for Lambda and pipeline diagnostics.
   - CloudWatch metrics/alarms for: guardrail block rate, PII detections, and injection detections (thresholds parameterized; default moderate).
6. CI/CD MUST be provided via AWS CodePipeline:
   - Source (e.g., CodeCommit or GitHub connection), Build (lint/validate CFN), and Deploy (CloudFormation) stages.
   - Parameterized environment values (env = `dev`, region = `us-west-2`).
7. Invocation context MUST be documented for application teams:
   - Prescribe use of Bedrock `guardrailIdentifier` and selected `version` in invocations.
   - Reference architecture: Lambda → API Gateway → Bedrock.
8. Templates MUST be modular:
   - One master template orchestrating nested stacks for IAM, KMS, Guardrails, and Observability.
9. Naming conventions MUST use safe defaults:
   - Prefix pattern: `bedrock-gr-{env}-{region}` (e.g., `bedrock-gr-dev-usw2`).

## Non-Goals (Out of Scope)

- Application code changes, client libraries, or SDK wrappers.
- Production or multi-account/multi-region rollouts (dev-only, single account, `us-west-2`).
- Data pipeline hardening (e.g., training data provenance) beyond infra mapping noted here.
- Detailed model/tool sandboxing or agent tool policy beyond what Guardrails provides by configuration.
- Knowledge-base grounding and hallucination mitigation beyond defaults.

## Design Considerations (Optional)

- Modular nested stacks to isolate concerns and ease future promotion to stage/prod.
- Parameterize thresholds, blocklists, and denied topics per environment; defaults remain conservative in `dev`.
- Validate CFN with cfn-lint in the pipeline; require change sets for guarded deployments.
- Prefer Claude 3 Haiku as the primary model for `dev` cost efficiency; support others via parameters.

## Technical Considerations (Optional)

- Primary models (dev): Anthropic Claude 3 Haiku; embeddings: Amazon Titan Text Embeddings G1. These are suggestive and parameterizable.
- IAM policies:
  - Administration role: permissions on `bedrock:*Guardrail*`, `bedrock:List*`, `cloudformation:*` (scoped to stacks), `kms:Describe*` and `kms:Decrypt/Encrypt` on the CMK, `cloudtrail:LookupEvents` (read), and pipeline needs.
  - Runtime role: `bedrock:InvokeModel*` limited to allowed models; permissions to pass `guardrailIdentifier` and `version` in invocation; no permissions to mutate guardrails.
- KMS key policy grants: CI/CD role, admin role, and read for runtime if needed (logs only; avoid overgranting).
- Observability:
  - CloudTrail trail for Bedrock API activity (region `us-west-2`).
  - CloudWatch metric filters/alarms driven by Lambda logs and/or custom metrics emitted on block/redaction events.
  - Retention policies (e.g., 30 days in `dev`).
- CI/CD:
  - CodePipeline with CodeBuild step running `cfn-lint` and `cfn-nag` (advisory in `dev`).
  - CloudFormation deploy with parameter overrides for env/region/thresholds.

## OWASP LLM Top 10 (2023) Mapping

The following mapping aligns each OWASP item to Bedrock Guardrail controls, CFN resources, and residual risk. Some risks cannot be fully mitigated by guardrails alone; residual controls and process are noted.

| OWASP (2023) | Primary Control in Scope | Key CFN Resources | Residual Risk / Notes |
| --- | --- | --- | --- |
| LLM01: Prompt Injection | Enable injection/jailbreak protections; deny topics; blocklists | `AWS::Bedrock::Guardrail`, `AWS::Bedrock::GuardrailVersion` | Cannot guarantee capture of novel attacks; app-side output handling still required. |
| LLM02: Insecure Output Handling | Safety filters; PII redaction; word/regex filters | `AWS::Bedrock::Guardrail*` | Downstream systems must sanitize/validate outputs; guardrails reduce but do not eliminate risk. |
| LLM03: Training Data Poisoning | Out of direct scope; document supply/training trust | Documentation; pipeline checks (advisory) | Infra cannot fix upstream data quality; add data provenance controls outside scope. |
| LLM04: Model Denial of Service | Throttling/alarms; monitor spike anomalies | `AWS::CloudWatch::Alarm`, API Gateway throttling (optional) | Rate limiting at API Gateway/Lambda advisable; not fully solved by guardrails. |
| LLM05: Supply Chain Vulnerabilities | Pin model set; least privilege; CI security scans | IAM roles/policies, CodePipeline | Vet third-party models/tools; SBOM/attestations out of scope here. |
| LLM06: Sensitive Information Disclosure | PII detection with redaction; denied topics | `AWS::Bedrock::Guardrail*` | Context leakage still possible; app must avoid echoing secrets; use KMS and least privilege. |
| LLM07: Insecure Plugin Design | Limit external tool access by policy text; deny risky topics | `AWS::Bedrock::Guardrail*` | True tool/plugin isolation requires app/agent sandboxing beyond scope. |
| LLM08: Excessive Agency | Constrain capabilities via policy text and runtime roles | `AWS::IAM::Role`, `AWS::Bedrock::Guardrail*` | Human-in-the-loop and approvals recommended in app logic (out of scope). |
| LLM09: Overreliance | Policy text encouraging uncertainty/refusal; alarms on anomaly | Guardrail policy text; CloudWatch alarms | Requires product/process measures (disclaimers, review) beyond infra. |
| LLM10: Model Theft | Limit access via IAM; log/alert unusual access | `AWS::IAM::Role`, `AWS::CloudTrail::Trail`, `AWS::KMS::Key` | Full model IP protection largely provider-side; focus on access logging and IAM. |

## Success Metrics

- CFN deploys successfully and creates guardrails with configured categories/PII/topics in `us-west-2` (`dev`).
- Example test calls demonstrate blocks/redactions per policy (via sample Lambda invocations).
- Logs and metrics are visible; alarms trigger on configured thresholds.
- Documentation mapping OWASP items to implemented controls and residual risk is present in the repo.

## Open Questions

- Provide any initial deny-topics, word lists, or regex patterns to include by default in `dev`?
- Desired default thresholds for block-rate and detection alarms (e.g., 5% 5m average)?
- Preferred source provider for the pipeline (CodeCommit vs GitHub connection)?

## Deliverables

- CFN master template orchestrating nested stacks:
  - IAM stack: admin/runtime roles and policies.
  - KMS stack: CMK and key policy.
  - Guardrails stack: `AWS::Bedrock::Guardrail` and `AWS::Bedrock::GuardrailVersion` with parameterized policies.
  - Observability stack: CloudTrail trail, CloudWatch log groups/metrics/alarms.
- CodePipeline definition for `dev` with lint/validate/deploy stages.
- README with deployment instructions and test steps for sample invocations including `guardrailIdentifier` and `version`.

## Parameters (Illustrative)

- `Environment`: default `dev`.
- `RegionOverride`: default `us-west-2`.
- `GuardrailNamePrefix`: default `bedrock-gr-dev-usw2`.
- `SafetyThresholdPreset`: default `balanced`.
- `EnablePIIRedaction`: default `true`.
- `DeniedTopics`: default empty list.
- `WordBlocklist`: default empty list.
- `RegexBlocklist`: default empty list.
- `AlarmBlockRateThreshold`: default moderate (e.g., 0.05).
- `AlarmPIIDetectionsThreshold`: default moderate.
- `AlarmInjectionDetectionsThreshold`: default moderate.

## Runtime Invocation Guidance

- Application teams SHOULD invoke Bedrock with the deployed `guardrailIdentifier` and selected `version`.
- Reference path: API Gateway → Lambda → Bedrock `InvokeModel` with guardrail parameters.
- For `dev`, prefer Claude 3 Haiku; other models can be allowed via parameter updates.


