import os
from pathlib import Path

def load_env_file(path: Path = Path().cwd() / '.env'):
    with open(path, "r") as f:
        for line in f:
            line = line.strip()
            if not line or line.startswith("#"):
                continue

            key, value = line.split("=", 1)
            os.environ[key.strip()] = value.strip()
