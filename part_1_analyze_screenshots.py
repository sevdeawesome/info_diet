
#!/usr/bin/env python3
import os
import sys
import json
import base64
from pathlib import Path
from openai import OpenAI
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
      "presentation_context": "string or null",  // "quoted for mockery", "ratio'd", "negative quote tweet", "approving share", "neutral display", etc.
      "content_sentiment": number,  // VALUE IN (-100, 100). -100: very negative, 0: neutral, 100: very positive
      "content_beneficiary": "string or null",  // who benefits from this content? E.g. "State actors, companies, lobbying organizations, political parties, etc."
      "foreign_interference": "string or null"  // what elements of the content indicate potential foreign information operations? Refer to the US Government Accountability Office definition. null if none detected.
    }
  ]
}

For "presentation_context":
- If content appears to be shown TO BE DISAGREED WITH (quote tweets, ratios, "look at this bad take"), note that
- If it's unclear why it's in the feed, use "neutral display"
- This captures HOW the algorithm is presenting this to you, not just WHAT it says

Return ONLY the JSON.
"""

def analyze_screenshot(image_path, client, previous_result=None):
    ext = os.path.splitext(str(image_path))[-1].lower()
    # Default to png if not detected
    if ext in ['.jpg', '.jpeg']:
        mime_type = 'image/jpeg'
    else:
        mime_type = 'image/png'

    with open(image_path, 'rb') as f:
        image_bytes = f.read()
        image_data = base64.standard_b64encode(image_bytes).decode("utf-8")

    # Add context from previous screenshot if available
    context_prompt = PROMPT
    if previous_result and previous_result.get("is_media") and previous_result.get("platform"):
        context_prompt = f"""CONTEXT: The previous screenshot (10 seconds ago) was on {previous_result['platform']}.
If this screenshot looks like it could be the same platform (e.g., fullscreen video with no UI), assume it's still {previous_result['platform']}.

{PROMPT}"""

    # Prepare message for OpenAI API
    messages = [
        {
            "role": "user",
            "content": [
                {
                    "type": "text",
                    "text": context_prompt,
                },
                {
                    "type": "image_url",
                    "image_url": {
                        "url": f"data:{mime_type};base64,{image_data}"
                    }
                }
            ]
        }
    ]
    response = client.chat.completions.create(
        model="gpt-4o",
        messages=messages,
        max_tokens=1024
    )

    # Extract JSON from response (remove markdown code fences if present)
    text = response.choices[0].message.content.strip()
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

    client = OpenAI()

    image_extensions = {'.png', '.jpg', '.jpeg'}
    screenshots = sorted([f for f in input_folder.iterdir() if f.suffix.lower() in image_extensions])

    previous_result = None
    for screenshot in screenshots:
        try:
            print(f"Processing {screenshot.name}...")
            result = analyze_screenshot(screenshot, client, previous_result)

            output_path = output_folder / f"{screenshot.stem}.json"
            with open(output_path, 'w') as f:
                json.dump(result, f, indent=2)

            print(f"  ✓ Saved to {output_path}")
            previous_result = result
        except Exception as e:
            print(f"  ✗ Error: {e}")

if __name__ == "__main__":
    main()
