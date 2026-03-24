"""
01_download_npa.py
Download NPA (National Police Agency) traffic accident open data for 2019-2024.

Data source:
  https://www.npa.go.jp/publications/statistics/koutsuu/opendata/index_opendata.html

File types downloaded per year:
  - honhyo (本票): one record per accident, 58 columns, Shift_JIS encoded
  - hojuhyo (補充票): one record per party involved, Shift_JIS encoded

URL pattern (confirmed for 2020):
  https://www.npa.go.jp/publications/statistics/koutsuu/opendata/{year}/honhyo_{year}.csv
  https://www.npa.go.jp/publications/statistics/koutsuu/opendata/{year}/hojuhyo_{year}.csv

Note: URL pattern is consistent across years (2019-2024).
      If a URL returns 404, check the year-specific HTML page:
      https://www.npa.go.jp/publications/statistics/koutsuu/opendata/{year}/opendata_{year}.html
"""

import time
import logging
from pathlib import Path

import requests

# -----------------------------------------------------------------------
# Configuration
# -----------------------------------------------------------------------
BASE_URL = "https://www.npa.go.jp/publications/statistics/koutsuu/opendata"
YEARS = list(range(2019, 2025))  # 2019-2024
FILE_TYPES = ["honhyo", "hojuhyo"]  # main record, supplementary record

RAW_DIR = Path(__file__).parent.parent / "data" / "raw" / "npa"
REQUEST_DELAY_SEC = 3  # be polite to the server
TIMEOUT_SEC = 300      # large files (~60MB for honhyo)
CHUNK_SIZE = 1024 * 1024  # 1MB chunks

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
)
logger = logging.getLogger(__name__)


def build_url(year: int, file_type: str) -> str:
    """Construct CSV download URL for a given year and file type."""
    return f"{BASE_URL}/{year}/{file_type}_{year}.csv"


def download_file(url: str, dest_path: Path) -> bool:
    """
    Download a file from url to dest_path.
    Returns True on success, False on failure.
    Uses streaming to handle large files (~60MB).
    """
    if dest_path.exists():
        logger.info("Already exists, skipping: %s", dest_path.name)
        return True

    logger.info("Downloading: %s", url)
    try:
        response = requests.get(url, stream=True, timeout=TIMEOUT_SEC)
        response.raise_for_status()

        dest_path.parent.mkdir(parents=True, exist_ok=True)
        with open(dest_path, "wb") as f:
            for chunk in response.iter_content(chunk_size=CHUNK_SIZE):
                f.write(chunk)

        file_size_mb = dest_path.stat().st_size / 1024 / 1024
        logger.info("Saved: %s (%.1f MB)", dest_path.name, file_size_mb)
        return True

    except requests.exceptions.HTTPError as e:
        logger.error("HTTP error for %s: %s", url, e)
        # clean up partial download
        if dest_path.exists():
            dest_path.unlink()
        return False
    except requests.exceptions.RequestException as e:
        logger.error("Request failed for %s: %s", url, e)
        if dest_path.exists():
            dest_path.unlink()
        return False


def download_all() -> None:
    """
    Download all NPA traffic accident CSV files for 2019-2024.
    Organizes files as: data/raw/npa/{year}/{file_type}_{year}.csv
    """
    RAW_DIR.mkdir(parents=True, exist_ok=True)

    success_count = 0
    failure_count = 0
    failed_urls = []

    for year in YEARS:
        year_dir = RAW_DIR / str(year)
        year_dir.mkdir(exist_ok=True)

        for file_type in FILE_TYPES:
            url = build_url(year, file_type)
            dest_path = year_dir / f"{file_type}_{year}.csv"

            ok = download_file(url, dest_path)
            if ok:
                success_count += 1
            else:
                failure_count += 1
                failed_urls.append(url)

            # polite delay between requests
            if not dest_path.exists() or ok:
                time.sleep(REQUEST_DELAY_SEC)

    logger.info("Download complete. Success: %d, Failed: %d", success_count, failure_count)

    if failed_urls:
        logger.warning("Failed URLs (manual download required):")
        for url in failed_urls:
            logger.warning("  %s", url)
        logger.warning(
            "Manual download: visit the year-specific page at "
            "https://www.npa.go.jp/publications/statistics/koutsuu/opendata/{year}/opendata_{year}.html"
        )


def print_manual_download_instructions() -> None:
    """
    Print manual download instructions if automated download fails.
    """
    print("\n=== Manual Download Instructions ===")
    print("If automatic download fails, visit these URLs and save the CSV files:")
    print(f"Target directory: {RAW_DIR}/{{year}}/")
    print()
    for year in YEARS:
        print(f"  Year {year}:")
        print(f"    Page: {BASE_URL}/{year}/opendata_{year}.html")
        for file_type in FILE_TYPES:
            url = build_url(year, file_type)
            print(f"    {file_type}: {url}")
        print()
    print("File encoding: Shift_JIS (CP932)")
    print("Expected sizes: honhyo ~60MB/year, hojuhyo ~3MB/year")


if __name__ == "__main__":
    print_manual_download_instructions()
    download_all()
