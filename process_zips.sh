#!/usr/bin/env bash
set -euo pipefail

# Check if directory argument is provided
if [ $# -eq 0 ]; then
    echo "Usage: $0 /path/to/directory"
    exit 1
fi

TARGET_DIR="$1"

# Make sure the directory exists
if [ ! -d "$TARGET_DIR" ]; then
    echo "Error: Directory '$TARGET_DIR' does not exist."
    exit 1
fi

cd "$TARGET_DIR"

# 1️⃣ Unzip all zip files in the target directory
for zipfile in *.zip; do
    [ -f "$zipfile" ] || continue
    echo "Unzipping $zipfile..."
    unzip -q "$zipfile" -d "${zipfile%.zip}"
done

# 2️⃣ Rename files in each folder
for folder in */; do
    folder_name="${folder%/}"  # remove trailing slash

    # Rename *-main.* files
    for file in "$folder"*"-main".*; do
        [ -f "$file" ] || continue
        ext="${file##*.}"
        mv "$file" "$folder/${folder_name}-main.${ext}"
    done

    # Rename *-overlay.* files
    for file in "$folder"*"-overlay".*; do
        [ -f "$file" ] || continue
        ext="${file##*.}"
        mv "$file" "$folder/${folder_name}-overlay.${ext}"
    done
done

# 3️⃣ Move all files from subfolders to current directory
find . -mindepth 2 -type f -exec mv -i {} . \;

# 4️⃣ Delete empty folders
find . -type d -empty -delete

# 5️⃣ Delete all zip files
rm -f *.zip

echo "✅ Finished processing zips and renaming files."
