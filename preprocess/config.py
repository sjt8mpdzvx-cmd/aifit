import os
from pathlib import Path

# Google Drive base folder.
# Set GOOGLE_DRIVE_BASE to avoid hardcoding, e.g.
# setx GOOGLE_DRIVE_BASE "G:\My Drive\aifit"
BASE_DIR = Path(os.environ.get("GOOGLE_DRIVE_BASE", r"G:\My Drive\aifit"))

# Raw data locations (expected layout)
RAW_IMAGES_DIR = BASE_DIR / "rawdata" / "images"
RAW_LABELS_DIR = BASE_DIR / "rawdata" / "labels"

# Output locations
OUT_IMAGES_DIR = BASE_DIR / "extracted" / "images"
OUT_LABELS_DIR = BASE_DIR / "extracted" / "labels"
OUT_MEDIAPIPE_DIR = BASE_DIR / "extracted" / "mediapipe"

# Target exercises
TARGET_EXERCISES = {
    "27": "exercise_27",
    "35": "exercise_35",
}
