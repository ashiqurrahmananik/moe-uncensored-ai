"""The agent's guard rails, without a model: the sandbox refuses what is outside
the workspace, and edit_file refuses an ambiguous replacement.

    python -m unittest discover -s tests -p "test_*.py"
"""
import os
import shutil
import sys
import tempfile
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "c"))
sys.path.insert(0, os.path.join(ROOT, "moe"))

import agent  # noqa: E402


class Sandbox(unittest.TestCase):
    def setUp(self):
        self.root = tempfile.mkdtemp(prefix="moe-agent-")
        self.workspace = agent.Workspace(self.root)

    def tearDown(self):
        shutil.rmtree(self.root, ignore_errors=True)

    def test_a_relative_path_inside_is_allowed(self):
        inside = self.workspace.resolve("sub/file.txt", write=True)
        self.assertTrue(inside.startswith(self.workspace.root))

    def test_the_root_itself_is_inside(self):
        self.assertEqual(self.workspace.resolve("."), self.workspace.root)

    def test_escaping_the_workspace_is_refused(self):
        for path in ("../x.txt", "..\\x.txt", "a/../../x.txt", "C:\\Windows\\win.ini",
                     "/etc/passwd", "\\\\server\\share\\x"):
            with self.subTest(path=path):
                with self.assertRaises(agent.ToolError):
                    self.workspace.resolve(path)

    def test_a_folder_is_not_writable_as_a_file(self):
        os.makedirs(os.path.join(self.root, "dir"))
        with self.assertRaises(agent.ToolError):
            self.workspace.resolve("dir", write=True)

    def test_write_then_read_through_the_tools(self):
        result = agent.run_tool("write_file", {"path": "a/b.txt", "content": "one\ntwo\n"},
                                self.workspace)
        self.assertIn("wrote", result)
        self.assertTrue(os.path.isfile(os.path.join(self.root, "a", "b.txt")))
        self.assertIn("two", agent.run_tool("read_file", {"path": "a/b.txt"}, self.workspace))

    def test_edit_refuses_an_ambiguous_or_missing_match(self):
        agent.run_tool("write_file", {"path": "a.txt", "content": "x\nx\n"}, self.workspace)
        with self.assertRaises(agent.ToolError):
            agent.run_tool("edit_file", {"path": "a.txt", "old": "x", "new": "y"},
                           self.workspace)
        with self.assertRaises(agent.ToolError):
            agent.run_tool("edit_file", {"path": "a.txt", "old": "zzz", "new": "y"},
                           self.workspace)

    def test_edit_replaces_exactly_once(self):
        agent.run_tool("write_file", {"path": "a.txt", "content": "one\ntwo\n"}, self.workspace)
        agent.run_tool("edit_file", {"path": "a.txt", "old": "two", "new": "three"},
                       self.workspace)
        with open(os.path.join(self.root, "a.txt"), encoding="utf-8") as handle:
            self.assertEqual(handle.read(), "one\nthree\n")

    def test_grep_finds_and_filters(self):
        agent.run_tool("write_file", {"path": "s.py", "content": "needle = 1\n"},
                       self.workspace)
        agent.run_tool("write_file", {"path": "s.txt", "content": "needle\n"}, self.workspace)
        hits = agent.run_tool("grep", {"pattern": "needle", "include": "*.py"},
                              self.workspace)
        self.assertIn("s.py", hits)
        self.assertNotIn("s.txt", hits)

    def test_the_tool_list_matches_the_dispatcher(self):
        names = {tool["function"]["name"] for tool in agent.TOOLS}
        self.assertEqual(names, {"list_files", "read_file", "grep", "write_file",
                                 "edit_file", "run_command"})
        with self.assertRaises(agent.ToolError):
            agent.run_tool("rm_rf", {}, self.workspace)

    def test_binary_read_is_refused_not_sent(self):
        with open(os.path.join(self.root, "b.bin"), "wb") as handle:
            handle.write(b"abc\x00def")
        with self.assertRaises(agent.ToolError) as caught:
            agent.run_tool("read_file", {"path": "b.bin"}, self.workspace)
        self.assertIn("binary", str(caught.exception))

    def test_sanitize_strips_control_bytes_from_a_request(self):
        messages = [
            {"role": "user", "content": "a\x00b"},
            {"role": "assistant", "content": None,
             "tool_calls": [{"id": "c1", "type": "function",
                             "function": {"name": "run_command",
                                          "arguments": '{"command": "x\x01y"}'}}]},
        ]
        clean = agent.sanitize_messages(messages)
        self.assertEqual(clean[0]["content"], "ab")
        self.assertEqual(clean[1]["tool_calls"][0]["function"]["arguments"],
                         '{"command": "xy"}')
        self.assertEqual(messages[0]["content"], "a\x00b")   # history untouched


if __name__ == "__main__":
    unittest.main()
