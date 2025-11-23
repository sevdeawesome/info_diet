#!/usr/bin/env python3
import sys
import json
from pathlib import Path
from collections import Counter

def main():
    if len(sys.argv) != 2:
        print("Usage: python part_3_create_report.py <total_json_path>")
        sys.exit(1)

    total_json_path = Path(sys.argv[1])

    with open(total_json_path) as f:
        data = json.load(f)

    # Calculate platform distribution
    platform_data = []
    all_topics = []
    highlights = []

    for platform, info in data["platforms"].items():
        platform_data.append({
            "name": platform,
            "minutes": info["seconds"] / 60
        })

        # Collect topics
        for item in info["content_items"]:
            if item.get("topic"):
                all_topics.append(item["topic"])

        # Get highlights (first 3 items per platform)
        for item in info["content_items"][:3]:
            highlights.append({
                "platform": platform,
                "author": item.get("author", "Unknown"),
                "content": item.get("content", ""),
                "type": item.get("content_type", "")
            })

    # Topic distribution
    topic_counter = Counter(all_topics)
    topic_data = [{"name": topic, "count": count} for topic, count in topic_counter.most_common(10)]

    # Generate HTML
    html = f"""<!DOCTYPE html>
<html>
<head>
    <meta charset="UTF-8">
    <title>Media Diet Report</title>
    <script src="https://cdn.jsdelivr.net/npm/chart.js"></script>
</head>
<body style="font-family: Arial; max-width: 1200px; margin: 40px auto; padding: 20px;">
    <h1>Media Diet Report</h1>
    <p>Total time: {data['total_media_seconds'] / 60:.1f} minutes</p>

    <h2>Platform Distribution</h2>
    <canvas id="platformChart" width="400" height="200"></canvas>

    <h2>Top Topics</h2>
    <canvas id="topicChart" width="400" height="200"></canvas>

    <h2>Highlights</h2>
    <div>
"""

    for highlight in highlights:
        html += f"""
        <div style="border: 1px solid #ccc; padding: 15px; margin: 10px 0;">
            <strong>{highlight['platform']}</strong> - {highlight['type']}
            {f"<br>By: {highlight['author']}" if highlight['author'] else ""}
            <p>{highlight['content'][:200]}{'...' if len(highlight['content']) > 200 else ''}</p>
        </div>
"""

    html += """
    </div>

    <script>
"""

    # Platform chart data
    html += f"""
        new Chart(document.getElementById('platformChart'), {{
            type: 'pie',
            data: {{
                labels: {json.dumps([p['name'] for p in platform_data])},
                datasets: [{{
                    data: {json.dumps([p['minutes'] for p in platform_data])},
                    backgroundColor: ['#FF6384', '#36A2EB', '#FFCE56', '#4BC0C0', '#9966FF']
                }}]
            }},
            options: {{
                responsive: false,
                plugins: {{
                    legend: {{ position: 'right' }}
                }}
            }}
        }});

        new Chart(document.getElementById('topicChart'), {{
            type: 'bar',
            data: {{
                labels: {json.dumps([t['name'][:30] for t in topic_data])},
                datasets: [{{
                    label: 'Mentions',
                    data: {json.dumps([t['count'] for t in topic_data])},
                    backgroundColor: '#36A2EB'
                }}]
            }},
            options: {{
                responsive: false,
                indexAxis: 'y',
                plugins: {{
                    legend: {{ display: false }}
                }}
            }}
        }});
    </script>
</body>
</html>
"""

    # Save report
    output_path = total_json_path.parent / "report.html"
    with open(output_path, 'w') as f:
        f.write(html)

    print(f"✓ Report saved to {output_path}")

if __name__ == "__main__":
    main()
