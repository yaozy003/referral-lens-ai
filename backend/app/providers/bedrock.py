import json

from app.config import Settings
from app.models.evidence import ExtractedField
from app.providers.base import AIProvider


class BedrockProvider(AIProvider):
    name = "aws-bedrock"

    def __init__(self, settings: Settings):
        if not settings.bedrock_model_id:
            raise RuntimeError("Bedrock provider requires BEDROCK_MODEL_ID.")
        try:
            import boto3
        except ImportError as exc:
            raise RuntimeError("Install the backend with the bedrock extra to use AWS Bedrock.") from exc
        self.model_id = settings.bedrock_model_id
        self.client = boto3.client("bedrock-runtime", region_name=settings.aws_region)

    async def extract_field(self, field_name: str, query: str, chunks: list[dict]) -> ExtractedField:
        prompt = (
            "Extract only the requested referral field as JSON with value, status and evidence. "
            "Do not infer facts beyond the chunks.\n\n"
            f"Field: {field_name}\nQuery: {query}\nChunks:\n{json.dumps(chunks, ensure_ascii=False)}"
        )
        data = self._converse(prompt)
        return ExtractedField.model_validate_json(data)

    async def answer_question(self, question: str, chunks: list[dict]) -> dict:
        prompt = (
            "Answer only with grounded evidence. Return JSON with answer, supported and evidence. "
            "If insufficient, use the exact abstention sentence.\n\n"
            f"Question: {question}\nChunks:\n{json.dumps(chunks, ensure_ascii=False)}"
        )
        return json.loads(self._converse(prompt))

    def _converse(self, prompt: str) -> str:
        response = self.client.converse(
            modelId=self.model_id,
            messages=[{"role": "user", "content": [{"text": prompt}]}],
            inferenceConfig={"temperature": 0, "maxTokens": 1600},
        )
        return response["output"]["message"]["content"][0]["text"]
