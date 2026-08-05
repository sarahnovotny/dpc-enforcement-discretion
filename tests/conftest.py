import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent  # ASDS_thesis/
sys.path.insert(0, str(REPO_ROOT / "scripts"))
