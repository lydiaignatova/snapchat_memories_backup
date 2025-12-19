#!/usr/bin/env python3
import os
import re
import shutil
from datetime import datetime
from tqdm import tqdm
import argparse

def get_date_folder_from_filename(filename):
    match = re.match(r"(\d{4})[-_](\d{2})[-_](\d{2})[-_](\d{2})[-_](\d{2})[-_](\d{2})", filename)
    if not match:
        return None
    year, month, day, hour, minute, second = map(int, match.groups())
    return f"{year:04d}_{month:02d}"

def main():
    parser = argparse.ArgumentParser(description="Sort Snapchat Memories into folders by date in filename")
    parser.add_argument("--src_dir", type=str, required=True, help="Source directory containing media files")
    parser.add_argument("--dst_dir", type=str, required=True, help="Destination directory for sorted files")
    args = parser.parse_args()

    src_dir = args.src_dir
    dst_dir = args.dst_dir
    os.makedirs(dst_dir, exist_ok=True)

    all_files = [f for f in os.listdir(src_dir) if f.lower().endswith((".jpg", ".jpeg", ".png", ".mp4"))]

    for f in tqdm(all_files, desc="Sorting files by filename date"):
        folder_name = get_date_folder_from_filename(f)
        if folder_name is None:
            print(f"No date found in filename: {f}, skipping.")
            continue

        target_folder = os.path.join(dst_dir, folder_name)
        os.makedirs(target_folder, exist_ok=True)

        src_path = os.path.join(src_dir, f)
        dst_path = os.path.join(target_folder, f)

        try:
            shutil.move(src_path, dst_path)
        except Exception as e:
            print(f"Failed to move {f}: {e}")

if __name__ == "__main__":
    main()
