"""Run local checks from any working directory."""
from pathlib import Path
import subprocess
import sys

if __name__ == "__main__":
    sys.exit(subprocess.call([sys.executable, "-m", "unittest", "discover", "-v"],
                             cwd=Path(__file__).resolve().parent))
