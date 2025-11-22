
#!/usr/bin/env python3
import os
import sys
import json
from pathlib import Path
from google import genai
from google.genai import types
from dotenv import load_dotenv

load_dotenv()

PROMPT = """
You are a content consumption tracker. Analyze this screenshot and return ONLY valid JSON:

{
  "is_media": boolean, #social media or news? Is this part of the users information diet? If false this will be thrown out
  "platform": "string or null", #EG 'twitter', 'new york times' 'chatgpt or gemini chat' all lower case
  "content_items": [
    {
      "author": "string or null",
      "content_type": "post|article|video|comment",
      "content": "xyz", #The content of the tweet (in words), or News article title + or first few sentences
      "topic": "string or null",
      "content_perspective": "string or null",  // what stance does THIS specific content express
      "presentation_context": "string or null"  // "quoted for mockery", "ratio'd", "negative quote tweet", "approving share", "neutral display", etc.
    }
  ]
}

For "presentation_context":
- If content appears to be shown TO BE DISAGREED WITH (quote tweets, ratios, "look at this bad take"), note that
- If it's unclear why it's in the feed, use "neutral display"
- This captures HOW the algorithm is presenting this to you, not just WHAT it says

Return ONLY the JSON.
"""

def analyze_screenshot(image_path, client):
    with open(image_path, 'rb') as f:
        image_bytes = f.read()

    response = client.models.generate_content(
        model='gemini-2.5-flash',
        contents=[
            types.Part.from_bytes(data=image_bytes, mime_type='image/jpeg'),
            PROMPT
        ]
    )

    # Extract JSON from response (remove markdown code blocks if present)
    text = response.text.strip()
    if text.startswith('```json'):
        text = text[7:]
    if text.startswith('```'):
        text = text[3:]
    if text.endswith('```'):
        text = text[:-3]

    return json.loads(text.strip())

def main():
    if len(sys.argv) != 3:
        print("Usage: python analyze_media_usage.py <input_screenshot_folder> <output_json_folder>")
        sys.exit(1)

    input_folder = Path(sys.argv[1])
    output_folder = Path(sys.argv[2])
    output_folder.mkdir(parents=True, exist_ok=True)

    client = genai.Client()

    image_extensions = {'.png', '.jpg', '.jpeg'}
    screenshots = [f for f in input_folder.iterdir() if f.suffix.lower() in image_extensions]

    for screenshot in screenshots:
        try:
            print(f"Processing {screenshot.name}...")
            result = analyze_screenshot(screenshot, client)

            output_path = output_folder / f"{screenshot.stem}.json"
            with open(output_path, 'w') as f:
                json.dump(result, f, indent=2)

            print(f"  ✓ Saved to {output_path}")
        except Exception as e:
            print(f"  ✗ Error: {e}")

if __name__ == "__main__":
    main()
