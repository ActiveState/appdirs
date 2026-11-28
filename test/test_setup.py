import os
import runpy
import sys
import types
import unittest
import warnings


class TestSetupDeprecation(unittest.TestCase):
    def test_setup_deprecation_metadata_and_warning(self):
        captured = {}

        def fake_setup(**kwargs):
            captured.update(kwargs)

        fake_setuptools = types.ModuleType("setuptools")
        fake_setuptools.setup = fake_setup
        setup_path = os.path.join(
            os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
            "setup.py",
        )

        orig_setuptools = sys.modules.get("setuptools")
        sys.modules["setuptools"] = fake_setuptools
        try:
            with warnings.catch_warnings(record=True) as caught:
                warnings.simplefilter("always")
                runpy.run_path(setup_path, run_name="__main__")
        finally:
            if orig_setuptools is None:
                sys.modules.pop("setuptools", None)
            else:
                sys.modules["setuptools"] = orig_setuptools

        self.assertIn(
            "Development Status :: 7 - Inactive",
            captured["classifiers"],
        )
        self.assertNotIn(
            "Development Status :: 5 - Production/Stable",
            captured["classifiers"],
        )
        self.assertIn("deprecated", captured["description"].lower())
        self.assertIn("platformdirs", captured["description"].lower())
        self.assertTrue(
            any(
                issubclass(w.category, DeprecationWarning)
                and "platformdirs" in str(w.message).lower()
                for w in caught
            ),
            "Expected a DeprecationWarning mentioning platformdirs",
        )


if __name__ == "__main__":
    unittest.main()
