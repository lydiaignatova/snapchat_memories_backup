#!/usr/bin/env python3

import argparse
import re
import requests
from pathlib import Path
from bs4 import BeautifulSoup

import time 
import mimetypes
import re
from urllib.parse import urlparse
from tqdm import tqdm 

import time
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry

def make_session():
    session = requests.Session()

    retry = Retry(
        total=3,                   # initial request + 2 retries
        backoff_factor=2,
        status_forcelist=[429, 500, 502, 503, 504],
        allowed_methods=["GET"]
    )

    adapter = HTTPAdapter(max_retries=retry)
    session.mount("https://", adapter)

    session.headers.update({
        "User-Agent": "Mozilla/5.0",
        "X-Snap-Route-Tag": "mem-dmd",
        "Accept": "*/*",
        "Connection": "keep-alive",
    })

    return session


HEADERS = {
    "User-Agent": "Mozilla/5.0",
    "X-Snap-Route-Tag": "mem-dmd"
}


def safe_filename(ts: str, ext: str) -> str:
    safe_ts = ts.replace(" ", "_").replace(":", "-")
    return f"{safe_ts}_Snapchat{ext}"



def infer_extension(response, url: str) -> str:
    """
    Infer file extension from HTTP response and URL.
    Preserves jpg/png/mp4/zip correctly.
    """

    # 1️⃣ Content-Disposition header (best case)
    cd = response.headers.get("Content-Disposition", "")
    match = re.search(r'filename="?.+?(\.[a-zA-Z0-9]+)"?', cd)
    if match:
        return match.group(1).lower()

    # 2️⃣ Content-Type header
    content_type = response.headers.get("Content-Type", "").split(";")[0].strip()
    if content_type:
        ext = mimetypes.guess_extension(content_type)
        if ext:
            return ext

    # 3️⃣ Try to infer from URL path
    path = urlparse(url).path
    ext = Path(path).suffix
    if ext:
        return ext.lower()

    # 4️⃣ Fallback (unknown binary)
    return ".bin"


def download_all(html_path: Path, out_dir: Path, delay: float):

    session = make_session()

    out_dir.mkdir(parents=True, exist_ok=True)

    with html_path.open("r", encoding="utf-8") as f:
        soup = BeautifulSoup(f, "lxml")

    rows = soup.find_all("tr")
    total = 0
    downloaded = 0

    existing_files = {f.name for f in out_dir.iterdir() if f.is_file()}

    print(f"Found {len(rows)} memories to download. Output directory already contains {len(existing_files)} files.")
    for row in tqdm(rows):
        cols = row.find_all("td")
        if not cols:
            continue

        timestamp = cols[0].get_text(strip=True)
        if not timestamp or "UTC" not in timestamp:
            continue

        link = row.find("a", onclick=True)
        if not link:
            continue

        match = re.search(r"downloadMemories\('(.+?)'", link["onclick"])
        if not match:
            continue

        url = match.group(1)

        # ⚡ Compute filename first (without downloading)
        temp_ext = Path(urlparse(url).path).suffix or ".bin"  # fallback extension from URL
        filename = safe_filename(timestamp, temp_ext)
        filepath = out_dir / filename

        if filename in existing_files or filepath.exists():
            print(f"   ↪ {filename} already exists, skipping")
            continue

        print(f"⬇️  Processing {timestamp}")

        try:
            # r = requests.get(url, headers=HEADERS, timeout=60)
            r = session.get(url, timeout=60)
            time.sleep(delay)
            r.raise_for_status()

            ext = infer_extension(r, url)
            filename = safe_filename(timestamp, ext)
            filepath = out_dir / filename

            with open(filepath, "wb") as f:
                f.write(r.content)

            downloaded += 1
            print(f"   ✅ saved as {filename}")

        except Exception as e:
            print(f"   ❌ failed: {e}")

        total += 1

    print("\nDone.")
    print(f"Attempted: {total}")
    print(f"Downloaded: {downloaded}")


def main():
    parser = argparse.ArgumentParser(
        description="Download Snapchat Memories from exported HTML"
    )
    parser.add_argument(
        "--html",
        type=Path,
        help="Path to Snapchat export HTML file"
    )
    parser.add_argument(
        "--output",
        type=Path,
        help="Directory to save downloaded media"
    )
    parser.add_argument(
        "--delay",
        type=float,
        default=0.75,
        help="Seconds to wait between requests (default: 0.75)"
    )

    args = parser.parse_args()

    if not args.html.exists():
        raise FileNotFoundError(f"HTML file not found: {args.html}")

    download_all(args.html, args.output, args.delay)


if __name__ == "__main__":
    main()
