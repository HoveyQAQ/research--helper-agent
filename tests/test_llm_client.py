import json
import os
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from research_agent.llm_client import ChatClient, LLMConfig


class ChatClientTests(unittest.TestCase):
    def test_builds_openai_compatible_xiaomi_request(self):
        captured = {}

        class FakeResponse:
            def __enter__(self):
                return self

            def __exit__(self, exc_type, exc, tb):
                return False

            def read(self):
                return json.dumps(
                    {"choices": [{"message": {"content": "analysis result"}}]}
                ).encode("utf-8")

        def fake_urlopen(request, timeout):
            captured["url"] = request.full_url
            captured["headers"] = dict(request.header_items())
            captured["body"] = json.loads(request.data.decode("utf-8"))
            captured["timeout"] = timeout
            return FakeResponse()

        client = ChatClient(
            LLMConfig(
                api_key="sk-test",
                base_url="https://api.xiaomimimo.com/v1",
                model="mimo-v2.5-pro",
            )
        )

        with patch("research_agent.llm_client.urlopen", fake_urlopen):
            result = client.complete("system prompt", "user prompt")

        self.assertEqual(result, "analysis result")
        self.assertEqual(captured["url"], "https://api.xiaomimimo.com/v1/chat/completions")
        self.assertEqual(captured["body"]["model"], "mimo-v2.5-pro")
        self.assertEqual(captured["body"]["messages"][0]["role"], "system")
        self.assertIn("Bearer sk-test", captured["headers"]["Authorization"])

    def test_config_can_load_from_dotenv_file(self):
        with tempfile.TemporaryDirectory() as tmp:
            env_path = Path(tmp) / ".env"
            env_path.write_text(
                "\n".join(
                    [
                        "XIAOMI_API_KEY=sk-dotenv",
                        "XIAOMI_BASE_URL=https://api.xiaomimimo.com/v1",
                        "XIAOMI_MODEL=mimo-v2.5-pro",
                    ]
                ),
                encoding="utf-8",
            )
            original = os.environ.get("XIAOMI_API_KEY")

            try:
                os.environ.pop("XIAOMI_API_KEY", None)
                config = LLMConfig.from_env(env_path=env_path)
            finally:
                if original is not None:
                    os.environ["XIAOMI_API_KEY"] = original

        self.assertEqual(config.api_key, "sk-dotenv")
        self.assertEqual(config.base_url, "https://api.xiaomimimo.com/v1")
        self.assertEqual(config.model, "mimo-v2.5-pro")


if __name__ == "__main__":
    unittest.main()
