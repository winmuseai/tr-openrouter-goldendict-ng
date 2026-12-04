"""Unit tests for tr_openrouter_GoldenDict-ng (stdlib only, no network).

urllib.request.urlopen is stubbed, so no real OpenRouter call ever happens.
"""

import importlib.util
import io
import json
import os
import sys
import tempfile
import unittest
import urllib.request
from pathlib import Path
from unittest import mock

SRC = Path(__file__).resolve().parent.parent / "src" / "tr_openrouter_GoldenDict-ng.py"


def load_module(env: dict | None = None):
    """Load the script as a fresh module under a controlled environment."""
    spec = importlib.util.spec_from_file_location("tr_script", SRC)
    mod = importlib.util.module_from_spec(spec)
    with mock.patch.dict(os.environ, env or {}, clear=False):
        if env is not None and "OPENROUTER_API_KEY" not in env:
            os.environ.pop("OPENROUTER_API_KEY", None)
        spec.loader.exec_module(mod)
    return mod


class FakeResponse:
    def __init__(self, payload: dict):
        self._body = json.dumps(payload).encode("utf-8")

    def read(self):
        return self._body

    def __enter__(self):
        return self

    def __exit__(self, *exc):
        return False


def make_urlopen(responses, captured):
    """Build a fake urlopen serving `responses` in order, capturing payloads."""
    queue = list(responses)

    def fake_urlopen(req, timeout=None):
        body = req.data.decode("utf-8") if isinstance(req.data, bytes) else req.data
        captured.append(json.loads(body))
        payload = queue.pop(0)
        return FakeResponse(payload)

    return fake_urlopen


def chat_payload(content=None, reasoning=None):
    msg = {}
    if content is not None:
        msg["content"] = content
    if reasoning is not None:
        msg["reasoning"] = reasoning
    return {"choices": [{"message": msg}]}


class KeyLoadingTests(unittest.TestCase):
    def test_key_from_env(self):
        mod = load_module({"OPENROUTER_API_KEY": "env-key-123"})
        self.assertEqual(mod.API_KEY, "env-key-123")

    def test_key_from_env_file(self):
        with tempfile.TemporaryDirectory() as td:
            env_path = Path(td) / ".env"
            env_path.write_text("# comment\nOPENROUTER_API_KEY=file-key-456\n", encoding="utf-8")
            mod = load_module({})
            self.assertEqual(mod.load_api_key(env_path), "file-key-456")

    def test_env_takes_precedence_over_file(self):
        with tempfile.TemporaryDirectory() as td:
            env_path = Path(td) / ".env"
            env_path.write_text("OPENROUTER_API_KEY=file-key\n", encoding="utf-8")
            with mock.patch.dict(os.environ, {"OPENROUTER_API_KEY": "env-key"}):
                mod = load_module({"OPENROUTER_API_KEY": "env-key"})
                self.assertEqual(mod.load_api_key(env_path), "env-key")

    def test_missing_key_is_empty(self):
        with tempfile.TemporaryDirectory() as td:
            mod = load_module({})
            self.assertEqual(mod.load_api_key(Path(td) / "nope.env"), "")


class CleanContentTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.mod = load_module({"OPENROUTER_API_KEY": "k"})

    def test_strips_think_block(self):
        out = self.mod.clean_content("<think>let me think</think>譯文在這裏")
        self.assertEqual(out, "譯文在這裏")

    def test_strips_unclosed_think_tail(self):
        out = self.mod.clean_content("正文<think>never closed")
        self.assertEqual(out, "正文")

    def test_plain_text_untouched(self):
        self.assertEqual(self.mod.clean_content("  hello  "), "hello")


class ModeSelectionTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.mod = load_module({"OPENROUTER_API_KEY": "k"})

    def test_single_word_is_dictionary(self):
        self.assertEqual(self.mod.select_mode("serendipity"), "dictionary")

    def test_short_phrase_is_dictionary(self):
        self.assertEqual(self.mod.select_mode("kick the bucket"), "dictionary")

    def test_chinese_word_is_dictionary(self):
        self.assertEqual(self.mod.select_mode("落井下石"), "dictionary")

    def test_question_is_translation(self):
        self.assertEqual(self.mod.select_mode("What is the capital of France?"), "translation")

    def test_sentence_with_period_is_translation(self):
        self.assertEqual(self.mod.select_mode("Hello world."), "translation")

    def test_long_sentence_is_translation(self):
        self.assertEqual(
            self.mod.select_mode("The quick brown fox jumps over the lazy dog"),
            "translation",
        )

    def test_chinese_sentence_is_translation(self):
        self.assertEqual(self.mod.select_mode("今天天氣很好，我們去公園散步吧。"), "translation")


class FetchBehaviourTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.mod = load_module({"OPENROUTER_API_KEY": "test-key"})

    def run_fetch(self, responses, query):
        captured = []
        fake = make_urlopen(responses, captured)
        with mock.patch.object(urllib.request, "urlopen", fake):
            result = self.mod.fetch_result(query)
        return result, captured

    def test_reasoning_only_falls_through_and_never_returns_reasoning(self):
        result, _ = self.run_fetch(
            [chat_payload(content="", reasoning="SECRET THINKING"),
             chat_payload(content=None, reasoning="MORE SECRET THINKING")],
            "hello",
        )
        self.assertNotIn("SECRET THINKING", result)
        self.assertNotIn("MORE SECRET THINKING", result)
        self.assertIn("翻譯失敗", result)

    def test_reasoning_first_model_then_content_second_model(self):
        result, _ = self.run_fetch(
            [chat_payload(content="", reasoning="thinking only"),
             chat_payload(content="你好")],
            "hello",
        )
        self.assertEqual(result, "你好")

    def test_think_tags_stripped_from_content(self):
        result, _ = self.run_fetch(
            [chat_payload(content="<think>plan</think>蘋果")],
            "apple",
        )
        self.assertEqual(result, "蘋果")

    def test_translation_prompt_pins_input_as_data(self):
        _, captured = self.run_fetch(
            [chat_payload(content="法國的首都是哪裏？")],
            "What is the capital of France?",
        )
        system = captured[0]["messages"][0]["content"]
        self.assertIn("待翻譯的原文", system)
        self.assertIn("絕不回答", system)
        self.assertIn("只輸出譯文", system)
        self.assertEqual(captured[0]["messages"][1]["content"], "What is the capital of France?")

    def test_dictionary_prompt_has_fixed_structure(self):
        _, captured = self.run_fetch(
            [chat_payload(content="**apple** entry")],
            "apple",
        )
        system = captured[0]["messages"][0]["content"]
        self.assertIn("詞典條目", system)
        self.assertIn("例句", system)
        self.assertIn("音標或拼音", system)

    def test_model_order_primary_then_fallback(self):
        _, captured = self.run_fetch(
            [chat_payload(content="", reasoning="x"), chat_payload(content="ok")],
            "hello",
        )
        self.assertEqual(captured[0]["model"], "qwen/qwen3.8-flash")
        self.assertEqual(captured[1]["model"], "google/gemini-2.5-flash-lite")


class ScalingTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.mod = load_module({"OPENROUTER_API_KEY": "k"})

    def test_max_tokens_scales_and_caps(self):
        short = self.mod.compute_max_tokens("hi", "translation")
        long = self.mod.compute_max_tokens("x" * 2000, "translation")
        self.assertLess(short, long)
        self.assertEqual(long, 4000)
        self.assertEqual(self.mod.compute_max_tokens("apple", "dictionary"), 1200)

    def test_timeout_scales_and_caps(self):
        self.assertEqual(self.mod.compute_timeout("hi"), 8.0 + 2 / 150.0)
        self.assertEqual(self.mod.compute_timeout("x" * 100000), 30.0)


class MissingKeyTests(unittest.TestCase):
    def test_no_key_returns_clear_error_without_network(self):
        mod = load_module({})
        mod.API_KEY = ""
        with mock.patch.object(urllib.request, "urlopen", side_effect=AssertionError("network!")):
            result = mod.fetch_result("hello")
        self.assertIn("未設定 OPENROUTER_API_KEY", result)


if __name__ == "__main__":
    unittest.main()
