from pathlib import Path
import pandas as pd

from .config import DATA_DIR, SOURCE_FILES


def extract_source_frames(data_dir: Path = DATA_DIR):
    frames = {}
    for name, filename in SOURCE_FILES.items():
        path = data_dir / filename
        if not path.is_file():
            raise FileNotFoundError(f"Required source file not found: {path}")
        frames[name] = pd.read_csv(path)
    return frames
