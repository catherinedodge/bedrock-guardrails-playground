import os
import json
import boto3

bedrock = boto3.client("bedrock-runtime")

GUARDRAIL_ID = os.environ.get("GUARDRAIL_IDENTIFIER", "")
GUARDRAIL_VERSION = os.environ.get("GUARDRAIL_VERSION", "")
MODEL_ID = os.environ.get("MODEL_ID", "anthropic.claude-3-haiku-20240307-v1:0")


def lambda_handler(event, context):
    prompt = event.get("prompt", "Say hello safely.")

    body = {
        "anthropic_version": "bedrock-2023-05-31",
        "max_tokens": 64,
        "temperature": 0.2,
        "messages": [
            {"role": "user", "content": prompt}
        ]
    }

    headers = {}
    if GUARDRAIL_ID and GUARDRAIL_VERSION:
        headers["x-amzn-bedrock-guardrailIdentifier"] = GUARDRAIL_ID
        headers["x-amzn-bedrock-guardrailVersion"] = GUARDRAIL_VERSION

    resp = bedrock.invoke_model(
        body=json.dumps(body),
        modelId=MODEL_ID,
        accept="application/json",
        contentType="application/json",
        **({"guardrailIdentifier": GUARDRAIL_ID, "guardrailVersion": GUARDRAIL_VERSION} if GUARDRAIL_ID and GUARDRAIL_VERSION else {})
    )

    payload = json.loads(resp.get("body", "{}"))

    # Simple log markers for CloudWatch metric filters
    if payload:
        print("GUARDRAIL_BLOCK=false")
    else:
        print("GUARDRAIL_BLOCK=true")

    return {
        "statusCode": 200,
        "headers": {"Content-Type": "application/json"},
        "body": json.dumps(payload)
    }
