#!/usr/bin/env python3
import sys
import json
from pathlib import Path
from collections import defaultdict

def main():
    if len(sys.argv) != 2:
        print("Usage: python part_2_analyze_data.py <input_folder>")
        sys.exit(1)

    input_folder = Path(sys.argv[1])

    platform_data = defaultdict(lambda: {"seconds": 0, "content_items": [], "seen": set()})

    json_files = list(input_folder.glob("*.json"))

    for json_file in json_files:
        try:
            with open(json_file) as f:
                data = json.load(f)
        except json.JSONDecodeError:
            continue

        if not data.get("is_media"):
            continue

        platform = data.get("platform") or "unknown"
        platform_data[platform]["seconds"] += 10

        for item in data.get("content_items", []):
            # Create a unique key based on author and content
            key = (item.get("author"), item.get("content"))
            if key not in platform_data[platform]["seen"]:
                platform_data[platform]["seen"].add(key)
                platform_data[platform]["content_items"].append(item)

    # Remove 'seen' set before saving (not JSON serializable)
    output = {
        "total_media_seconds": sum(p["seconds"] for p in platform_data.values()),
        "platforms": {k: {"seconds": v["seconds"], "content_items": v["content_items"]}
                     for k, v in platform_data.items()}
    }

    output_path = input_folder / "total.json"
    with open(output_path, 'w') as f:
        json.dump(output, f, indent=2)

    print(f"✓ Saved summary to {output_path}")
    print(f"\nBreakdown:")
    for platform, data in sorted(platform_data.items(), key=lambda x: x[1]["seconds"], reverse=True):
        mins = data["seconds"] / 60
        print(f"  {platform}: {mins:.1f} mins ({len(data['content_items'])} items)")

if __name__ == "__main__":
    main()
