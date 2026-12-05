import unittest
from unittest import mock

from pywails import ConfigError, Target


class TargetTests(unittest.TestCase):
    def test_key_joins_os_and_arch(self):
        self.assertEqual(Target("linux", "arm64").key, "linux-arm64")

    def test_host_maps_names(self):
        with mock.patch("pywails.target.sys.platform", "win32"), mock.patch(
            "pywails.target.machine", return_value="AMD64"
        ):
            self.assertEqual(Target.host(), Target("windows", "amd64"))

    def test_host_rejects_unknown_architecture(self):
        with mock.patch("pywails.target.machine", return_value="riscv64"):
            with self.assertRaises(ConfigError):
                Target.host()

    def test_unknown_os_has_no_platform(self):
        with self.assertRaises(ConfigError):
            Target("plan9", "amd64").platform

    def test_platform_properties(self):
        self.assertEqual(Target("windows", "amd64").platform.exe_suffix, ".exe")
        self.assertEqual(Target("linux", "amd64").platform.stub, "launcher")


if __name__ == "__main__":
    unittest.main()
