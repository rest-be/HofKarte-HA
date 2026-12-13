"""Abhängigkeiten und Mindestversion (Sicherheitsvorgabe seit 2026.12.0).

Hintergrund: Am 10.12.2026 wurden kritische Schwachstellen in der
JSON-Bibliothek ``orjson`` veröffentlicht; Home Assistant behob sie in
2026.12.2. HofKarte bringt keine eigenen Abhängigkeiten mit und nutzt
``orjson`` nicht selbst; die Mindestversion in ``hacs.json`` stellt sicher,
dass HACS keine Installation auf verwundbaren Home-Assistant-Versionen
anbietet.
"""

from __future__ import annotations

import json
import re
from pathlib import Path

_WURZEL = Path(__file__).resolve().parents[3]
_PAKET = _WURZEL / "custom_components" / "hofkarte"


def _version(text: str) -> tuple[int, ...]:
    return tuple(int(teil) for teil in re.findall(r"\d+", text)[:3])


def test_mindestversion_home_assistant_enthaelt_orjson_fix() -> None:
    hacs = json.loads((_WURZEL / "hacs.json").read_text(encoding="utf-8"))
    assert _version(hacs["homeassistant"]) >= (2026, 12, 2)


def test_keine_eigenen_python_abhaengigkeiten() -> None:
    manifest = json.loads((_PAKET / "manifest.json").read_text(encoding="utf-8"))
    assert manifest["requirements"] == []


def test_quellcode_nutzt_orjson_nicht_direkt() -> None:
    gefunden = [
        str(datei.relative_to(_WURZEL))
        for datei in _PAKET.rglob("*.py")
        if "tests" not in datei.parts
        and re.search(r"\b(import|from)\s+orjson\b", datei.read_text(encoding="utf-8"))
    ]
    assert gefunden == []


def test_testabhaengigkeiten_sind_festgelegt() -> None:
    zeilen = [
        z.strip()
        for z in (_WURZEL / "requirements_test.txt").read_text(encoding="utf-8").splitlines()
        if z.strip() and not z.lstrip().startswith("#")
    ]
    assert zeilen, "requirements_test.txt darf nicht leer sein"
    assert all("==" in z for z in zeilen), f"nicht festgelegt: {zeilen}"


def test_keine_versehentlichen_dateien_im_ausgelieferten_ordner() -> None:
    gefunden = [
        p.name
        for p in _PAKET.rglob("*")
        if p.is_file()
        and "tests" not in p.parts
        and "__pycache__" not in p.parts
        and p.name in {".DS_Store", "Thumbs.db"}
    ]
    assert gefunden == []
