"""Makes the skill's scripts importable from the tests."""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SKILL = ROOT / "skills" / "encounter-builder"
sys.path.insert(0, str(SKILL / "scripts"))
