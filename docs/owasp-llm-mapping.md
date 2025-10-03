## OWASP LLM Top 10 (2023) ↔ Bedrock Guardrails Mapping

- LLM01: Prompt Injection
  - Guardrail controls: ContentPolicyConfig (PROMPT_ATTACK), TopicPolicyConfig (deny topics), Word/Regex blocklists
  - Files: `cfn/guardrails.yaml` (filters and policies)

- LLM02: Insecure Output Handling
  - Guardrail controls: PII redaction (SensitiveInformationPolicyConfig), safety filters, blocklists
  - Files: `cfn/guardrails.yaml`

- LLM03: Training Data Poisoning
  - Infra note: Out of scope for pure guardrails; document provenance/process. Observability aids detection.
  - Files: `README.md`, `cfn/observability.yaml`

- LLM04: Model Denial of Service
  - Guardrail/infra controls: Alarms on spikes; API throttling recommended (app-side). Dashboard visibility.
  - Files: `cfn/observability.yaml`

- LLM05: Supply Chain Vulnerabilities
  - Infra controls: Allowed model allowlist via IAM; pipeline validation (lint/nag)
  - Files: `cfn/iam.yaml`, `cicd/pipeline.yaml`

- LLM06: Sensitive Information Disclosure
  - Guardrail controls: SensitiveInformationPolicyConfig (PII ANONYMIZE/BLOCK), denied topics
  - Files: `cfn/guardrails.yaml`

- LLM07: Insecure Plugin Design
  - Guardrail controls: Topic/word/regex restrictions; prompt-attack filter
  - Files: `cfn/guardrails.yaml`

- LLM08: Excessive Agency
  - Infra controls: Least-privilege runtime role; restrict allowed model; policies discourage risky actions
  - Files: `cfn/iam.yaml`, `cfn/guardrails.yaml`

- LLM09: Overreliance
  - Guardrail controls: Policy text to encourage uncertainty/refusal on ungrounded topics; observability
  - Files: `cfn/guardrails.yaml`, `cfn/observability.yaml`

- LLM10: Model Theft
  - Infra controls: IAM restriction, CloudTrail logging, KMS encryption
  - Files: `cfn/iam.yaml`, `cfn/observability.yaml`, `cfn/kms.yaml`

See also the PRD mapping table in `tasks/0001-prd-bedrock-guardrails-owasp-llm-top-10.md` for risk notes and residual controls.

