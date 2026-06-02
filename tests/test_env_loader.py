import os
import tempfile
import unittest
from pathlib import Path

from research_agent.env_loader import load_env_file, merged_env


class EnvLoaderTests(unittest.TestCase):
    def test_load_env_file_supports_comments_quotes_and_plain_values(self):
        with tempfile.TemporaryDirectory() as tmp:
            env_path = Path(tmp) / ".env"
            env_path.write_text(
                "\n".join(
                    [
                        "# local API config",
                        "XIAOMI_API_KEY=\"sk-local\"",
                        "XIAOMI_BASE_URL=https://api.xiaomimimo.com/v1",
                        "XIAOMI_MODEL='mimo-v2.5-pro'",
                        "",
                    ]
                ),
                encoding="utf-8",
            )

            loaded = load_env_file(env_path)

        self.assertEqual(loaded["XIAOMI_API_KEY"], "sk-local")
        self.assertEqual(loaded["XIAOMI_BASE_URL"], "https://api.xiaomimimo.com/v1")
        self.assertEqual(loaded["XIAOMI_MODEL"], "mimo-v2.5-pro")

    def test_merged_env_prefers_process_environment_over_dotenv(self):
        with tempfile.TemporaryDirectory() as tmp:
            env_path = Path(tmp) / ".env"
            env_path.write_text("XIAOMI_API_KEY=sk-from-dotenv\n", encoding="utf-8")
            original = os.environ.get("XIAOMI_API_KEY")

            try:
                os.environ["XIAOMI_API_KEY"] = "sk-from-shell"
                values = merged_env(env_path)
            finally:
                if original is None:
                    os.environ.pop("XIAOMI_API_KEY", None)
                else:
                    os.environ["XIAOMI_API_KEY"] = original

        self.assertEqual(values["XIAOMI_API_KEY"], "sk-from-shell")


if __name__ == "__main__":
    unittest.main()
