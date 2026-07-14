import os
import sys

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from app import get_page_module_name


def test_page_module_mapping_for_known_pages():
    assert get_page_module_name("Home") == "pages.Home"
    assert get_page_module_name("Symptom Checker") == "pages.Symptom_Checker"
    assert get_page_module_name("Unknown Page") is None
