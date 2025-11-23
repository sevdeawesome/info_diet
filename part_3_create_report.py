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
    platform_time = Counter()
    topic_time = Counter()
    topic_mentions = Counter()
    highlights = []

    for platform, info in data["platforms"].items():
        platform_time[platform] = info["seconds"] / 60

        # Track timestamps to attribute time to topics
        timestamp_topics = {}
        for item in info["content_items"]:
            timestamp = item.get("timestamp")
            if item.get("topic"):
                topics = [t.strip().lower() for t in item["topic"].split(",")]

                # Count mentions
                for topic in topics:
                    topic_mentions[topic] += 1

                # Track topics per timestamp for time attribution
                if timestamp:
                    if timestamp not in timestamp_topics:
                        timestamp_topics[timestamp] = []
                    timestamp_topics[timestamp].extend(topics)

        # Attribute 10 seconds per timestamp to each topic mentioned
        for timestamp, topics in timestamp_topics.items():
            unique_topics = set(topics)
            time_per_topic = 10 / len(unique_topics)
            for topic in unique_topics:
                topic_time[topic] += time_per_topic

        # Get highlights (first 3 items per platform)
        for item in info["content_items"][:3]:
            highlights.append({
                "platform": platform,
                "author": item.get("author", "Unknown"),
                "content": item.get("content", ""),
                "type": item.get("content_type", ""),
                "sentiment": item.get("content_sentiment", 0),
                "beneficiary": item.get("content_beneficiary", ""),
                "foreign_interference": item.get("foreign_interference", "")
            })

    # Topic distribution by time (top 10)
    topic_data = [{"name": topic, "seconds": seconds} for topic, seconds in topic_time.most_common(10)]

    # Platform distribution (top 10)
    platform_data = [{"name": platform, "minutes": minutes} for platform, minutes in platform_time.most_common(10)]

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

    <h2>Platform Distribution (Top 10)</h2>
    <canvas id="platformChart" width="600" height="300"></canvas>

    <h2>Top 10 Topics (by time spent)</h2>
    <canvas id="topicChart" width="600" height="400"></canvas>

    <h2>Highlights</h2>
    <div>
"""

    for i, highlight in enumerate(highlights):
        sentiment = highlight.get('sentiment', 0)
        beneficiary = highlight.get('beneficiary', '')
        foreign = highlight.get('foreign_interference', '')

        sentiment_color = '#28a745' if sentiment > 20 else ('#dc3545' if sentiment < -20 else '#6c757d')

        html += f"""
        <div style="border: 1px solid #ccc; padding: 15px; margin: 10px 0;">
            <strong>{highlight['platform']}</strong> - {highlight['type']}
            {f"<br>By: {highlight['author']}" if highlight['author'] else ""}
            <p>{highlight['content'][:200]}{'...' if len(highlight['content']) > 200 else ''}</p>
            <small style="color: #666;">
                Sentiment: <span style="color: {sentiment_color}; font-weight: bold;">{sentiment}</span>
                {f" | Beneficiary: {beneficiary}" if beneficiary else ""}
                {f" | <span style='color: #d9534f;'>⚠ Foreign interference indicators: {foreign}</span>" if foreign else ""}
            </small>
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
                    label: 'Seconds',
                    data: {json.dumps([t['seconds'] for t in topic_data])},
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
