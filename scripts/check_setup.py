"""Check the local setup without calling any API: Python, packages, .env, data files, ontology.

    python scripts/check_setup.py
"""

import importlib.util
import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
ok = True


def check(label, passed, hint=""):
    global ok
    ok &= bool(passed)
    print(f"{'ok  ' if passed else 'FAIL'}  {label}" + (f"  ({hint})" if hint and not passed else ""))


check(f"Python {sys.version.split()[0]} >= 3.11", sys.version_info >= (3, 11))
for pkg in ("cognee", "openai", "streamlit", "rdflib", "dotenv"):
    check(f"package {pkg}", importlib.util.find_spec(pkg), "pip install -r requirements.txt")

env = ROOT / ".env"
check(".env exists", env.exists(), "cp .env.example .env")
if env.exists():
    from dotenv import dotenv_values

    key = dotenv_values(env).get("LLM_API_KEY") or os.environ.get("LLM_API_KEY", "")
    check("LLM_API_KEY is set (value not shown)", key and key not in ("sk-...", "REDACTED"), "edit .env")

from ride_remembers import config  # noqa: E402
from ride_remembers.kb import articles  # noqa: E402

check(f"{len(config.steps()['steps'])} guided steps", len(config.steps()["steps"]) == 7)
check(f"{len(articles())} KB articles", len(articles()) == 4)
check(f"{len(config.members())} synthetic members", config.members())

if importlib.util.find_spec("rdflib"):
    import rdflib

    owl = next((ROOT / "ontology").glob("*.owl"))
    check(f"ontology parses ({len(rdflib.Graph().parse(owl))} triples)", True)

lock = config.COGNEE_DIR
print(f"info  Cognee storage: {lock} ({'exists' if lock.exists() else 'not loaded yet; the first run loads it'})")
print("\nSetup OK." if ok else "\nFix the FAIL lines above.")
sys.exit(0 if ok else 1)
