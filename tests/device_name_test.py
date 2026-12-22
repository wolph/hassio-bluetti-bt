import importlib.util
from pathlib import Path
import unittest

from bluetti_bt_lib import build_device
from bluetti_bt_lib.devices import DEVICES

# Load utils.py by path. Importing it through the package also runs the package
# __init__, which needs Home Assistant bluetooth dependencies that pip does not install.
UTILS_PATH = (
    Path(__file__).parent.parent / "custom_components" / "bluetti_bt" / "utils.py"
)
spec = importlib.util.spec_from_file_location("bluetti_bt_utils", UTILS_PATH)
utils = importlib.util.module_from_spec(spec)
spec.loader.exec_module(utils)

sanitize_device_name = utils.sanitize_device_name
repair_device_name = utils.repair_device_name


class TestDeviceName(unittest.TestCase):
    def test_sanitized_name_builds_device(self):
        # The config flow stores the sanitized name, which is later passed to build_device
        for name, cls in DEVICES.items():
            sanitized = sanitize_device_name(name + "12345678")
            self.assertIsInstance(build_device(sanitized), cls, sanitized)

    def test_invalid_characters_removed(self):
        self.assertEqual(
            sanitize_device_name("AC180\x00123-456 "),
            "AC180123456",
        )
        self.assertEqual(
            sanitize_device_name("Handsfree 2\x0022441000285013"),
            "Handsfree 222441000285013",
        )

    def test_repair_mangled_name(self):
        self.assertEqual(
            repair_device_name("H122441000285013", "Handsfree 1"),
            "Handsfree 122441000285013",
        )

    def test_repair_keeps_valid_names(self):
        for name in DEVICES:
            full_name = name + "12345678"
            self.assertEqual(repair_device_name(full_name, name), full_name)

    def test_repair_keeps_unrelated_names(self):
        self.assertEqual(repair_device_name("H1", "Handsfree 1"), "H1")
        self.assertEqual(repair_device_name("My battery", "Handsfree 1"), "My battery")
        self.assertEqual(repair_device_name("AC18012345678", ""), "AC18012345678")
