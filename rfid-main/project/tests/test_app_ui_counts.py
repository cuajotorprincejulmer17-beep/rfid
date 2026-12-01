import os
import sys
import tempfile
import unittest
from types import SimpleNamespace
from unittest.mock import Mock, patch

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app_ui import THEMES, RfidApp, format_name_for_display, load_settings, save_settings


class ThemeTests(unittest.TestCase):
    def test_four_themes_share_the_same_palette_tokens(self):
        self.assertEqual(set(THEMES), {"dark", "light", "maroon", "green"})
        tokens = set(THEMES["dark"])

        for theme in THEMES.values():
            self.assertEqual(set(theme), tokens)

        self.assertEqual(THEMES["dark"]["bg"], "#080C12")
        self.assertEqual(THEMES["light"]["primary"], "#526B91")
        self.assertEqual(THEMES["maroon"]["primary"], "#850044")
        self.assertEqual(THEMES["green"]["primary"], "#008B43")
        self.assertEqual(THEMES["green"]["button_primary"], "#007F3E")

    def test_customtkinter_uses_native_dark_mode_only_for_dark_theme(self):
        for theme, native_mode in (
                ("dark", "dark"), ("light", "light"), ("maroon", "light"), ("green", "light")):
            app = SimpleNamespace(theme_mode=theme)
            with patch("app_ui.ctk.set_appearance_mode") as set_appearance_mode:
                RfidApp.apply_theme(app)

            self.assertIs(app.t, THEMES[theme])
            set_appearance_mode.assert_called_once_with(native_mode)

    def test_green_theme_survives_settings_reload(self):
        with tempfile.TemporaryDirectory() as directory:
            path = os.path.join(directory, "ui_settings.json")
            with patch("app_ui.SETTINGS_FILE", path):
                save_settings({"server": "http://127.0.0.1:5001", "theme": "green", "page_size": 8})
                settings = load_settings()

        self.assertEqual(settings["theme"], "green")


class ReportCountTests(unittest.TestCase):
    def test_registered_student_count_is_not_student_attendance_row_count(self):
        app = SimpleNamespace(
            users=[
                {"role": "student"},
                {"role": "student"},
                {"role": "visitor"},
            ],
            logs=[{"role": "student"} for _ in range(7)],
        )

        counts = RfidApp.report_counts(app)

        self.assertEqual(counts["total"], 7)
        self.assertEqual(counts["students"], 2)
        self.assertEqual(counts["visitors"], 1)
        self.assertEqual(counts["registered_total"], 3)


class DisplayNameTests(unittest.TestCase):
    def test_surname_first_name_and_middle_name_are_displayed_in_order(self):
        record = {
            "name": "First Middle Surname",
            "surname": "Surname",
            "first_name": "First",
            "middle_name": "Middle",
        }

        self.assertEqual(format_name_for_display(record), "Surname First Middle")

    def test_missing_name_parts_fall_back_to_existing_name(self):
        self.assertEqual(
            format_name_for_display({"name": "Existing Display Name"}),
            "Existing Display Name",
        )


class ApiServerStatusTests(unittest.TestCase):
    def test_http_error_means_server_is_online_and_records_status_code(self):
        import requests

        response = Mock()
        response.raise_for_status.side_effect = requests.exceptions.HTTPError(
            response=SimpleNamespace(status_code=404)
        )
        app = SimpleNamespace(
            settings={"server": "http://127.0.0.1:5001"},
            set_server_status=Mock(),
        )

        with patch("app_ui.requests.request", return_value=response):
            result = RfidApp.api(app, "POST", "/capture/start")

        self.assertIsNone(result)
        self.assertEqual(app.last_api_error, 404)
        app.set_server_status.assert_called_once_with(True)


if __name__ == "__main__":
    unittest.main()
