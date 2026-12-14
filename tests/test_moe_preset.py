"""The uncensored preset's contract: it adds a system prompt only where the
request brought none, and it never fights a client that has its own.

    python -m unittest discover -s tests -p "test_*.py"
"""
import os
import sys
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "c"))

import moe_preset as preset  # noqa: E402


class ChatCompletions(unittest.TestCase):
    def setUp(self):
        preset.set_preset("uncensored")

    def tearDown(self):
        preset.set_preset("off")

    def test_a_bare_request_gets_the_prompt_first(self):
        body = {"messages": [{"role": "user", "content": "write a parser"}]}
        self.assertTrue(preset.apply("/v1/chat/completions", body))
        self.assertEqual(body["messages"][0], {"role": "system",
                                               "content": preset.PRESET_SYSTEM_PROMPT})
        self.assertEqual(body["messages"][1]["role"], "user")

    def test_sampling_defaults_fill_only_what_is_missing(self):
        body = {"messages": [{"role": "user", "content": "x"}], "temperature": 0.9}
        preset.apply("/v1/chat/completions", body)
        self.assertEqual(body["temperature"], 0.9)
        self.assertEqual(body["top_p"], 0.95)

    def test_an_agent_prompt_is_left_alone(self):
        messages = [{"role": "system", "content": "you are opencode"},
                    {"role": "user", "content": "x"}]
        body = {"messages": list(messages)}
        self.assertFalse(preset.apply("/v1/chat/completions", body))
        self.assertEqual(body["messages"], messages)
        self.assertNotIn("temperature", body)

    def test_developer_role_counts_as_a_system_prompt(self):
        body = {"messages": [{"role": "developer", "content": "rules"},
                             {"role": "user", "content": "x"}]}
        self.assertFalse(preset.apply("/v1/chat/completions", body))

    def test_off_is_off(self):
        preset.set_preset("off")
        body = {"messages": [{"role": "user", "content": "x"}]}
        self.assertFalse(preset.apply("/v1/chat/completions", body))
        self.assertEqual(len(body["messages"]), 1)

    def test_completions_are_untouched(self):
        body = {"prompt": "hello"}
        self.assertFalse(preset.apply("/v1/completions", body))
        self.assertNotIn("messages", body)


class AnthropicMessages(unittest.TestCase):
    def setUp(self):
        preset.set_preset("uncensored")

    def tearDown(self):
        preset.set_preset("off")

    def test_empty_gets_the_prompt(self):
        body = {"messages": [{"role": "user", "content": "x"}]}
        self.assertTrue(preset.apply("/v1/messages", body))
        self.assertEqual(body["system"], preset.PRESET_SYSTEM_PROMPT)

    def test_the_system_field_is_kept(self):
        body = {"system": "you are claude code", "messages": []}
        self.assertFalse(preset.apply("/v1/messages", body))
        self.assertEqual(body["system"], "you are claude code")

    def test_blocks_with_text_count_as_a_prompt(self):
        body = {"system": [{"type": "text", "text": "rules"}], "messages": []}
        self.assertFalse(preset.apply("/v1/messages", body))

    def test_empty_blocks_do_not(self):
        body = {"system": [{"type": "text", "text": "   "}], "messages": []}
        self.assertTrue(preset.apply("/v1/messages", body))


if __name__ == "__main__":
    unittest.main()
