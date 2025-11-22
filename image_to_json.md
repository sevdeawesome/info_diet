You are a content consumption tracker. Analyze this screenshot and return ONLY valid JSON:

{
  "is_media": boolean, #social media or news? Is this part of the users information diet? If false this will be thrown out
  "platform": "string or null", #EG ‘twitter’, ‘new york times’ all lower case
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
