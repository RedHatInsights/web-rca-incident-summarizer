"""Client for EnMaaS's Anthropic Messages API.

Replaces the `wordmill` package, which only supports OpenAI-compatible
endpoints and cannot talk to EnMaaS (Anthropic Messages API format).
"""

import logging
import os

import requests

log = logging.getLogger(__name__)

ANTHROPIC_VERSION = "2023-06-01"
DEFAULT_PROMPT = (
    "You are a helpful assistant. Write a summary for the following document using "
    "markdown syntax:\n\n{document}"
)
DEFAULT_MAX_TOKENS = 4096


def _get_env_vars():
    model_name = os.environ.get("LLM_MODEL_NAME")
    api_key = os.environ.get("LLM_API_KEY")
    base_url = os.environ.get("LLM_BASE_URL")

    if not all([model_name, api_key, base_url]):
        raise ValueError(
            "provide the following env vars to the app: LLM_MODEL_NAME, LLM_API_KEY, LLM_BASE_URL"
        )

    return model_name, api_key, base_url


class LlmClient:
    def __init__(self):
        self.model_name, self.api_key, self.base_url = _get_env_vars()

        self.session = requests.Session()
        self.session.headers.update(
            {
                "x-api-key": self.api_key,
                "anthropic-version": ANTHROPIC_VERSION,
                "content-type": "application/json",
            }
        )

    @staticmethod
    def validate_prompt(prompt: str):
        if "{document}" not in prompt:
            raise ValueError("prompt must contain key word '{document}'")

    def summarize(
        self, document: str, prompt: str = DEFAULT_PROMPT, max_tokens: int = DEFAULT_MAX_TOKENS
    ) -> str:
        self.validate_prompt(prompt)

        payload = {
            "model": self.model_name,
            "max_tokens": max_tokens,
            "messages": [
                {"role": "user", "content": prompt.format(document=document)}
            ],
        }

        response = self.session.post(self.base_url, json=payload, timeout=120)
        log.debug(
            'HTTP Request: POST %s "%d %s"',
            self.base_url,
            response.status_code,
            response.reason,
        )
        response.raise_for_status()

        result = response.json()
        content = result.get("content") or []
        if content and content[0].get("type") == "text":
            return content[0]["text"]

        log.error("Unexpected response format from LLM: %s", result)
        raise ValueError("unexpected response format from LLM")


llm_client = LlmClient()
