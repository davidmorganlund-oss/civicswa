"""This script now lives in the shared Civics engine, as civics/disasters.py
(github.com/davidmorganlund-oss/civics-engine). The nightly workflow checks
the engine out into engine/; to run locally, clone it there or set
CIVICS_ENGINE. This file loads the engine's copy under the same name, so
`python pipeline/disasters.py` and `import disasters` keep working."""
import importlib.util
import os
import sys
from pathlib import Path

_HERE = Path(__file__).resolve().parent
_ENGINE = Path(os.environ.get("CIVICS_ENGINE") or _HERE.parent / "engine") / "civics"
os.environ.setdefault("CIVICS_SITE", str(_HERE.parent))
if str(_ENGINE) not in sys.path:
    sys.path.insert(0, str(_ENGINE))
_spec = importlib.util.spec_from_file_location("disasters", _ENGINE / "disasters.py")
_mod = importlib.util.module_from_spec(_spec)
sys.modules["disasters"] = _mod  # anything that imports disasters gets the engine's
_spec.loader.exec_module(_mod)

if __name__ == "__main__":
    sys.exit(_mod.main())
