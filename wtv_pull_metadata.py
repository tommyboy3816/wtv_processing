# Install FFmpeg (so ffprobe is available in your PATH)
# pip install ffmpeg-python
#
# Absolutely — and this is a fun little project.
# WTV (Windows Media Center TV) files store their metadata in a Microsoft-specific container, 
#  but fortunately there are a couple of reliable ways to extract it in Python.
#
# Below is a working Python script that uses ffprobe (part of FFmpeg) to read metadata
#  from WTV files and then detect duplicates based on title, channel, and start time.
# This approach is robust because FFmpeg understands the WTV container very well.

import subprocess
import json
import os
from collections import defaultdict

def get_wtv_metadata(filepath):
    """Extract metadata from a WTV file using ffprobe."""
    cmd = [
        "ffprobe",
        "-v", "quiet",
        "-print_format", "json",
        "-show_format",
        "-show_streams",
        filepath
    ]

    result = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
    if result.returncode != 0:
        print(f"Error reading {filepath}: {result.stderr}")
        return None

    data = json.loads(result.stdout)
    return data.get("format", {}).get("tags", {})


def scan_directory_for_wtv(path):
    """Scan a directory recursively for WTV files."""
    wtv_files = []
    for root, _, files in os.walk(path):
        for f in files:
            if f.lower().endswith(".wtv"):
                wtv_files.append(os.path.join(root, f))
    return wtv_files


def find_duplicates(wtv_files):
    """Find duplicate recordings based on metadata."""
    metadata_map = defaultdict(list)

    for file in wtv_files:
        tags = get_wtv_metadata(file)
        if not tags:
            continue

        # Normalize keys that WTV typically contains
        title = tags.get("title", "").strip()
        channel = tags.get("WM/MediaStationCallSign", "").strip()
        start_time = tags.get("WM/WMRVEncodeTime", "").strip()

        key = (title, channel, start_time)
        metadata_map[key].append(file)

    # Return only entries with duplicates
    duplicates = {k: v for k, v in metadata_map.items() if len(v) > 1}
    return duplicates


if __name__ == "__main__":
    folder = r"C:\Users\Public\Recorded TV"  # change this to your folder
    wtv_files = scan_directory_for_wtv(folder)

    print(f"Found {len(wtv_files)} WTV files")

    duplicates = find_duplicates(wtv_files)

    if not duplicates:
        print("No duplicates found.")
    else:
        print("\nDuplicate recordings detected:\n")
        for meta, files in duplicates.items():
            title, channel, start = meta
            print(f"Title: {title}")
            print(f"Channel: {channel}")
            print(f"Start Time: {start}")
            print("Files:")
            for f in files:
                print("   ", f)
            print()
