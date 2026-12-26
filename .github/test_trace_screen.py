import json
import unittest
from unittest.mock import Mock

from trace_screen import summarize


class TraceTest(unittest.TestCase):
    def trace(self, *names):
        path = Mock()
        path.read_text.return_value = json.dumps([dict(name=name, cat="build", ph="X", args=dict(result="success", backtrace="'Compile SettingsUI (x86_64)'")) for name in names])
        return summarize(path)

    def test_control(self):
        self.assertEqual(self.trace("Create build description")["files"], [])

    def test_edit(self):
        result = self.trace("Compiling A.swift, B.swift", "Compiling A.swift", "Emitting module for SettingsUI", "Link Telegram.exe (x86_64)")
        self.assertEqual(result["files"], [("SettingsUI", "A.swift"), ("SettingsUI", "B.swift")])
        self.assertEqual(result["modules"], ["SettingsUI"])
        self.assertEqual(len(result["links"]), 1)

    def test_incomplete(self):
        with self.assertRaises(ValueError):
            self.trace("Compiling A.swift, ... (42 files)")
        with self.assertRaises(ValueError):
            self.trace()


if __name__ == "__main__":
    unittest.main()
