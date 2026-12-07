"""Pytest-Konfiguration: macht die Laufzeitmodule im Projekt-Root importierbar."""

import sys
from pathlib import Path

PROJEKT_ORDNER = Path(__file__).resolve().parent.parent
if str(PROJEKT_ORDNER) not in sys.path:
    sys.path.insert(0, str(PROJEKT_ORDNER))
