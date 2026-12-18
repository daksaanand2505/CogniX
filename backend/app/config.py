
import os
from pathlib import Path
from dotenv import load_dotenv

BACKEND_DIR = Path(__file__).resolve().parents[1]
load_dotenv(BACKEND_DIR / ".env")

QUICKCOMMERCE_API_KEY = os.getenv(
    "QUICKCOMMERCE_API_KEY", ""
).strip()

QUICKCOMMERCE_BASE_URL = "https://api.quickcommerceapi.com"

# Provider selection is explicit. Sample mode is always the safe default.
COGNIX_DATA_PROVIDER = os.getenv(
    "COGNIX_DATA_PROVIDER", "sample"
).strip().lower()

# Development search location: test PIN 600101.
# These coordinates are configurable and are not a personal delivery address.
QUICKCOMMERCE_LATITUDE = float(
    os.getenv("QUICKCOMMERCE_LATITUDE", "13.09039")
)

QUICKCOMMERCE_LONGITUDE = float(
    os.getenv("QUICKCOMMERCE_LONGITUDE", "80.19355")
)

QUICKCOMMERCE_TIMEOUT = float(
    os.getenv("QUICKCOMMERCE_TIMEOUT", "20")
)
