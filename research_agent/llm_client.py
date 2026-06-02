import json
import os
from dataclasses import dataclass
from typing import Optional
from urllib.error import URLError
from urllib.request import Request, urlopen


@dataclass(frozen=True)
class LLMConfig:
    api_key: Optional[str]
    base_url: str = "https://api.xiaomimimo.com/v1"
    model: str = "mimo-v2.5-pro"
    timeout_seconds: int = 60

    @classmethod
    def from_env(cls) -> "LLMConfig":
        return cls(
            api_key=os.getenv("XIAOMI_API_KEY") or os.getenv("OPENAI_API_KEY"),
            base_url=os.getenv("XIAOMI_BASE_URL", "https://api.xiaomimimo.com/v1"),
            model=os.getenv("XIAOMI_MODEL", "mimo-v2.5-pro"),
        )


class ChatClient:
    def __init__(self, config: LLMConfig):
        self.config = config

    def available(self) -> bool:
        return bool(self.config.api_key)

    def complete(self, system_prompt: str, user_prompt: str) -> str:
        if not self.config.api_key:
            raise RuntimeError("No API key configured. Set XIAOMI_API_KEY or OPENAI_API_KEY.")

        payload = {
            "model": self.config.model,
            "messages": [
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt},
            ],
            "temperature": 0.2,
        }
        request = Request(
            f"{self.config.base_url.rstrip('/')}/chat/completions",
            data=json.dumps(payload).encode("utf-8"),
            headers={
                "Authorization": f"Bearer {self.config.api_key}",
                "Content-Type": "application/json",
            },
            method="POST",
        )

        try:
            with urlopen(request, timeout=self.config.timeout_seconds) as response:
                data = json.loads(response.read().decode("utf-8"))
        except URLError as exc:
            raise RuntimeError(f"LLM request failed: {exc}") from exc

        return data["choices"][0]["message"]["content"]

