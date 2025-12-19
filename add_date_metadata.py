#!/usr/bin/env python3
"""
Update date metadata for Snapchat Memories.
Supports .jpg, .png, and .mp4 files based on timestamp in filename.
"""

import os
import re
import subprocess
from datetime import datetime
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
from tqdm import tqdm
from PIL import Image, PngImagePlugin
import piexif
import argparse

# Regex to parse timestamp: YYYY-MM-DD-HH-MM-SS
timestamp_re = re.compile(r"(\d{4})[-_](\d{2})[-_](\d{2})[-_](\d{2})[-_](\d{2})[-_](\d{2})")

def parse_timestamp(filename: str) -> datetime | None:
    match = timestamp_re.search(filename)
    if not match:
        return None
    return datetime(*map(int, match.groups()))

def update_jpg(file_path: Path, dt: datetime):
    exif_dict = piexif.load(str(file_path))
    dt_str = dt.strftime("%Y:%m:%d %H:%M:%S")
    exif_dict['0th'][piexif.ImageIFD.DateTime] = dt_str
    exif_dict['Exif'][piexif.ExifIFD.DateTimeOriginal] = dt_str
    exif_dict['Exif'][piexif.ExifIFD.DateTimeDigitized] = dt_str

    exif_bytes = piexif.dump(exif_dict)
    piexif.insert(exif_bytes, str(file_path))

# def update_png(file_path: Path, dt: datetime):
#     dt_str = dt.strftime("%Y:%m:%d %H:%M:%S")
#     img = Image.open(file_path)
#     meta = PngImagePlugin.PngInfo()
#     for k, v in img.info.items():
#         if isinstance(v, str):
#             meta.add_text(k, v)
#     meta.add_text("DateTime", dt_str)
#     img.save(file_path, pnginfo=meta)

# def update_mp4(file_path: Path, dt: datetime):
#     dt_str = dt.strftime("%Y-%m-%dT%H:%M:%S")
#     temp_file = file_path.with_suffix(file_path.suffix + ".temp.mp4")
#     try:
#         subprocess.run([
#             "ffmpeg", "-y", "-i", str(file_path),
#             "-metadata", f"creation_time={dt_str}",
#             str(temp_file)
#         ], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
#         os.replace(temp_file, file_path)
#     except subprocess.CalledProcessError:
#         if temp_file.exists():
#             temp_file.unlink()
#         print(f"Failed to update MP4 metadata for {file_path.name}")

def update_with_exiftool(file_path: Path, dt: datetime):
    """Set creation date using exiftool for PNG and MP4"""
    dt_str = dt.strftime("%Y:%m:%d %H:%M:%S")
    cmd = [
        "exiftool",
        "-overwrite_original",
        f"-DateTimeOriginal={dt_str}",
        f"-CreateDate={dt_str}",
        f"-MediaCreateDate={dt_str}",
        str(file_path)
    ]
    try:
        subprocess.run(cmd, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    except subprocess.CalledProcessError:
        print(f"Failed to update metadata for {file_path.name}")

def process_file(file_path: Path):
    dt = parse_timestamp(file_path.name)
    if not dt:
        print(f"Timestamp not found in filename: {file_path.name}")
        return
    if file_path.suffix.lower() in [".jpg", ".jpeg"]:
        update_jpg(file_path, dt)
    elif file_path.suffix.lower() == ".png":
        update_with_exiftool(file_path, dt)
    elif file_path.suffix.lower() == ".mp4":
        update_with_exiftool(file_path, dt)

def main():
    parser = argparse.ArgumentParser(description="Update date metadata for Snapchat Memories.")
    parser.add_argument("--src_dir", type=Path, help="Directory containing downloaded Snapchat Memories")
    parser.add_argument("--workers", type=int, default=4, help="Number of threads for processing files")
    args = parser.parse_args()

    if not args.src_dir.is_dir():
        print(f"Error: {args.src_dir} is not a valid directory")
        return

    files = [f for f in args.src_dir.iterdir() if f.is_file() and f.suffix.lower() in [".jpg", ".jpeg", ".png", ".mp4"]]
    if not files:
        print(f"No media files found in {args.src_dir}")
        return

    with ThreadPoolExecutor(max_workers=args.workers) as executor:
        list(tqdm(executor.map(process_file, files), total=len(files), desc="Updating media dates"))

if __name__ == "__main__":
    main()
