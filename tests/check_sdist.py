"""Check the published source archive contains documented example and tests."""
import sys
import tarfile
from pathlib import Path


archive = Path(sys.argv[1])
with tarfile.open(archive, "r:gz") as sdist:
    names = {"/".join(Path(name).parts[1:]) for name in sdist.getnames()}
    required = {
        "example/__init__.py", "example/settings.py", "example/urls.py",
        "uv.lock", "test_setup.py", "tests/__init__.py", "tests/test_mvp.py",
    }
    missing = required - names
    if missing:
        raise SystemExit(f"Source distribution is missing: {', '.join(sorted(missing))}")
