import json
import httpx

from app.config import Settings
from app.models.evidence import ExtractedField
from app.providers.base import AIProvider


class AzureFoundryProvider(AIProvider):
    name = "azure-foundry"

    def __init__(self, settings: Settings):
        if not settings.azure_foundry_endpoint or not settings.azure_foundry_api_key or not settings.azure_foundry_model:
            raise RuntimeError("Azure Foundry provider requires AZURE_FOUNDRY_ENDPOINT, AZURE_FOUNDRY_API_KEY and AZURE_FOUNDRY_MODEL.")
        self.endpoint = settings.azure_foundry_endpoint.rstrip("/")
        self.api_key = settings.azure_foundry_api_key
        self.model = settings.azure_foundry_model

    async def extract_field(self, field_name: str, query: str, chunks: list[dict]) -> ExtractedField:
        prompt = (
            "Extract only the requested referral field from the supplied chunks. "
            "Return JSON matching {\"value\": ..., \"status\": \"supported|missing|uncertain\", \"evidence\": []}. "
            "Do not infer facts that are not in the chunks.\n\n"
            f"Field: {field_name}\nQuery: {query}\nChunks:\n{json.dumps(chunks, ensure_ascii=False)}"
        )
        data = await self._chat(prompt)
        return ExtractedField.model_validate_json(data)

    async def answer_question(self, question: str, chunks: list[dict]) -> dict:
        prompt = (
            "Answer the question only if the chunks contain enough evidence. "
            "Return JSON with answer, supported and evidence. If insufficient, use the exact abstention sentence.\n\n"
            f"Question: {question}\nChunks:\n{json.dumps(chunks, ensure_ascii=False)}"
        )
        return json.loads(await self._chat(prompt))

    async def _chat(self, prompt: str) -> str:
        headers = {"api-key": self.api_key, "Content-Type": "application/json"}
        payload = {
            "model": self.model,
            "messages": [{"role": "user", "content": prompt}],
            "temperature": 0,
            "response_format": {"type": "json_object"},
        }
        async with httpx.AsyncClient(timeout=45) as client:
            response = await client.post(f"{self.endpoint}/chat/completions", headers=headers, json=payload)
            response.raise_for_status()
            body = response.json()
        return body["choices"][0]["message"]["content"]
