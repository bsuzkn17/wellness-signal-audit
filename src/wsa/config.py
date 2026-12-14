"""Fixed configuration. Values here are part of the frozen analysis plan (analysis_plan.md)."""

from __future__ import annotations

ZENODO_RECORD = "10033832"
ARCHIVE_NAME = "subjective.zip"
ARCHIVE_URL = f"https://zenodo.org/records/{ZENODO_RECORD}/files/{ARCHIVE_NAME}?download=1"
ARCHIVE_MD5 = "a3e86aeca611f77c9331a535eae00bf7"
LICENSE = "CC BY 4.0"
CITATION = (
    "Midoglu, C., Kjæreng Winther, A., Boeker, M. et al. A large-scale multivariate soccer athlete "
    "health, performance, and position monitoring dataset. Sci Data 11, 553 (2024). "
    "Data: https://doi.org/10.5281/zenodo.10033832 (CC BY 4.0)."
)

DATE_FORMAT = "%d.%m.%Y"
PLAYER_PREFIXES = ("TeamA-", "TeamB-")

# Documented scales (analysis_plan.md, section 3 item 4). Stress is ambiguous in the paper (1-5 vs 1-10).
ITEM_SCALES: dict[str, tuple[float, float] | None] = {
    "fatigue": (1, 5),
    "mood": (1, 5),
    "readiness": (1, 10),
    "sleep_quality": (1, 5),
    "soreness": (1, 5),
    "stress": (1, 5),  # paper ambiguous (1-5 vs 1-10); real data observed 1-5 (deviation D4)
    "sleep_duration": None,  # hours, continuous
}
WELLNESS_ITEMS = tuple(ITEM_SCALES)
LIKERT_1_5 = ("fatigue", "mood", "sleep_quality", "soreness", "stress")  # straight-line checks; stress added in D4

USED_FILES = tuple(f"wellness/{item}.csv" for item in WELLNESS_ITEMS) + (
    "training-load/daily_load.csv",
    "training-load/session.json",
)
EXCLUDED_DIRS = ("injury", "illness", "game-performance", "objective")

# Analysis constants (frozen)
MIN_REPORTS_PER_PLAYER = 30
LOW_WITHIN_SD = 0.25
LOW_WITHIN_SD_SENSITIVITY = (0.10, 0.35, 0.50)  # 0.35 added in deviation D3
# D3: the SD thresholds are only meaningful on 1-5 items; other items get entropy and modal share only
SD_THRESHOLD_ITEMS = tuple(i for i, sc in ITEM_SCALES.items() if sc == (1, 5))
N_LAGS = 7
GAP_DAYS = 7
TRAIN_FRACTION = 0.8
N_BOOTSTRAP = 1000
SEED = 20261211
TARGET = "readiness"
