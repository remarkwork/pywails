import unittest

from pywails.assets import HELPER_NAME, helper_script


class HelperScriptTests(unittest.TestCase):
    def test_script_exposes_storage_api(self):
        script = helper_script().decode()
        self.assertEqual(HELPER_NAME, "pywails.js")
        for name in ("window.pywails", "readJSON", "writeJSON", "readImage", "writeImage", "readText", "writeText"):
            self.assertIn(name, script)

    def test_script_targets_the_bound_store(self):
        self.assertIn("window.go.storage.Store", helper_script().decode())


if __name__ == "__main__":
    unittest.main()
