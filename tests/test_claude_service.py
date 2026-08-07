import unittest
from unittest.mock import patch

import httpx

from app.services.claude_service import analyze_resume


class ClaudeServiceTests(unittest.TestCase):
    def test_analyze_resume_uses_local_fallback_when_ollama_is_unavailable(self):
        with patch("app.services.claude_service.ollama.chat", side_effect=httpx.ConnectError("connection refused")):
            analysis = analyze_resume("Experienced Python engineer")

        self.assertIn("inferred_role", analysis)
        self.assertIn("summary", analysis)
        self.assertGreaterEqual(len(analysis["skills"]), 1)


if __name__ == "__main__":
    unittest.main()
