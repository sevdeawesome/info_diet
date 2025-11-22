# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

**Info Diet** is a tool designed to help users track and analyze their information consumption patterns on social media. The goal is to combat algorithmic polarization by:

1. Capturing screenshots of social media consumption every 10 seconds
2. Extracting content + presentation context (how content is framed: mockery, approval, neutral)
3. Generating report cards showing blind spots and radicalization patterns

**Current Status**: Early prototype focused on the collection layer - converting screenshots to structured JSON data about consumed content.

## Architecture

### Core Components

- **Image Analysis**: Uses Google's Gemini 2.5 Flash API to analyze screenshots and extract structured data
- **Prompt Engineering**: The system uses a carefully designed prompt (`image_to_json.md`) that instructs the model to extract:
  - Platform identification (Twitter/X, NYT, etc.)
  - Content items with author, type, actual content
  - **Critical distinction**: `content_perspective` (what the content says) vs `presentation_context` (how it's being shown to you - "quoted for mockery", "ratio'd", "approving share", etc.)

### Key Files

- `test_img_understanding.ipynb`: Working prototype that demonstrates the screenshot → JSON pipeline
- `image_to_json.md`: The prompt template that defines the extraction schema
- `screenshots/`: Directory containing screenshot samples for testing
- `.env`: Contains `GEMINI_API_KEY` for API authentication

## Development

### Setup

```bash
# Install dependencies
pip install google-genai python-dotenv

# Configure API key in .env
echo "GEMINI_API_KEY=your_key_here" > .env
```

### Testing the Prototype

```bash
# Run the Jupyter notebook
jupyter notebook test_img_understanding.ipynb
```

The notebook demonstrates:
1. Loading a screenshot from `screenshots/screenshot_page.png`
2. Sending it to Gemini with the extraction prompt
3. Getting back structured JSON with content + presentation context

## Important Concepts

**Presentation Context** is the critical innovation here. The system doesn't just track *what* you see, but *how* the algorithm presents it:
- "quoted for mockery" - content shown to trigger disagreement
- "ratio'd" - content shown being dunked on
- "negative quote tweet" - content framed negatively
- "approving share" - content endorsed
- "neutral display" - unclear framing

This distinction is essential for identifying algorithmic polarization patterns where opposing views are shown but framed to increase outrage rather than understanding.

## Next Steps (Not Yet Implemented)

- Screenshot capture automation (every 10 seconds)
- Data persistence layer for collected JSON
- Aggregation/analysis for daily/weekly report cards
- Sharing mechanism for maintaining "shared reality" with partners/friends
