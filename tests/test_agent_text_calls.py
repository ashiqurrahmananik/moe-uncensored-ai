"""The agent's text-call fallback: a Qwen block the server did not parse is
recovered instead of killing the turn.

    python -m unittest discover -s tests -p "test_*.py"
"""
import json
import os
import sys
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "c"))
sys.path.insert(0, os.path.join(ROOT, "moe"))

import agent  # noqa: E402


BLOCK = ("<tool_call>\n<function=read_file>\n<parameter=path>\n_agent_seed.txt\n"
         "</parameter>\n</function>\n</tool_call>")


class TextCalls(unittest.TestCase):
    def test_a_plain_block_is_one_call(self):
        calls, rest = agent.parse_text_calls(BLOCK)
        self.assertEqual(len(calls), 1)
        self.assertEqual(calls[0]["name"], "read_file")
        self.assertEqual(json.loads(calls[0]["arguments"]), {"path": "_agent_seed.txt"})
        self.assertEqual(rest, "")

    def test_prose_around_the_block_survives(self):
        calls, rest = agent.parse_text_calls("Let me look.\n" + BLOCK)
        self.assertEqual(len(calls), 1)
        self.assertEqual(rest.strip(), "Let me look.")

    def test_two_blocks_are_two_calls(self):
        calls, _rest = agent.parse_text_calls(BLOCK * 2)
        self.assertEqual([call["name"] for call in calls], ["read_file", "read_file"])

    def test_integers_are_coerced_from_the_schema(self):
        block = ("<tool_call>\n<function=list_files>\n<parameter=path>\n.\n</parameter>\n"
                 "<parameter=depth>\n3\n</parameter>\n</function>\n</tool_call>")
        calls, _rest = agent.parse_text_calls(block)
        self.assertEqual(json.loads(calls[0]["arguments"]), {"path": ".", "depth": 3})

    def test_a_command_keeps_its_newlines(self):
        block = ("<tool_call>\n<function=run_command>\n<parameter=command>\n"
                 "Write-Output one\nWrite-Output two\n</parameter>\n</function>\n</tool_call>")
        calls, _rest = agent.parse_text_calls(block)
        self.assertIn("Write-Output two", json.loads(calls[0]["arguments"])["command"])

    def test_text_without_a_block_is_left_alone(self):
        calls, rest = agent.parse_text_calls("no calls here")
        self.assertEqual(calls, [])
        self.assertEqual(rest, "no calls here")

    def test_a_block_without_a_function_is_ignored(self):
        calls, rest = agent.parse_text_calls("<tool_call>garbage</tool_call>")
        self.assertEqual(calls, [])
        self.assertIn("garbage", rest)

    def test_a_block_whose_opening_marker_was_eaten_still_parses(self):
        # what the gateway returns when it held `<tool_call>` back and then
        # failed to parse the rest: the call starts at `<function=`
        calls, rest = agent.parse_text_calls(
            "I'll read it.\n\n<function=read_file>\n<parameter=path>\n"
            "_agent_seed.txt\n</parameter>\n</function>\n</tool_call>")
        self.assertEqual(len(calls), 1)
        self.assertEqual(json.loads(calls[0]["arguments"]), {"path": "_agent_seed.txt"})
        self.assertEqual(rest, "I'll read it.")


if __name__ == "__main__":
    unittest.main()
