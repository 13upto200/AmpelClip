"""
Regression tests for CLI / subprocess stream UTF-8 encoding in
manage_translations.py.

Bug: On Windows with default cp1252 / OEM encoding, manage_translations.py
output German umlauts (Ü, ü, ä, ö) without stream reconfiguration, causing
UnicodeDecodeError in capturing readers (subprocess.run with encoding='utf-8')
and leaving stderr/stdout as None.
"""

import json
import subprocess
import sys

import manage_translations as scanner


def test_cli_stderr_utf8_encoding_on_invalid_catalog(tmp_path):
    """Verify that stderr emits valid UTF-8 with German umlauts on invalid catalog."""
    locales_dir = tmp_path / "locales"
    locales_dir.mkdir(parents=True)
    catalog = locales_dir / "translations.json"
    catalog.write_text("{broken-json", encoding="utf-8")

    process = subprocess.run(
        [sys.executable, scanner.__file__, str(tmp_path)],
        capture_output=True,
        text=True,
        encoding="utf-8",
        check=False,
    )
    assert process.returncode == 1
    assert process.stderr is not None
    assert "bleibt erhalten" in process.stderr
    assert "Übersetzungskatalog" in process.stderr or "Ungültiger" in process.stderr


def test_cli_stdout_utf8_encoding_on_catalog_scan(tmp_path):
    """Verify that stdout emits valid UTF-8 with German umlauts on catalog status."""
    locales_dir = tmp_path / "locales"
    locales_dir.mkdir(parents=True)
    catalog = locales_dir / "translations.json"
    catalog.write_text(
        json.dumps(
            {"Beispiel": {"de": "Beispiel", "en": "Example"}},
            ensure_ascii=False,
        ),
        encoding="utf-8",
    )

    (tmp_path / "app.py").write_text(
        'QLabel("Neuer Text mit Umlauten: Überprüfung")',
        encoding="utf-8",
    )

    process = subprocess.run(
        [sys.executable, scanner.__file__, str(tmp_path)],
        capture_output=True,
        text=True,
        encoding="utf-8",
        check=False,
    )
    assert process.returncode == 0
    assert process.stdout is not None
    assert "Übersetzungen" in process.stdout or "Einträge" in process.stdout
    assert catalog.exists()
    data = json.loads(catalog.read_text(encoding="utf-8"))
    assert "Beispiel" in data
    assert "Neuer Text mit Umlauten: Überprüfung" in data
