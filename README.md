# YouTube to LinkedIn Content Generator

Transform any YouTube video into multiple LinkedIn post formats using AI.

## Features

- **Text Post** - Hook + key insights + CTA
- **Carousel Script** - Slide-by-slide breakdown
- **Clip Suggestions** - Timestamps worth clipping for short-form
- **Thread/List Post** - Numbered takeaways
- **Hot Take Post** - Controversial angle from the content

## Setup

```bash
pip install -r requirements.txt
```

Create a `.env` file with your API key:
```
OPENAI_API_KEY=your_key_here
# OR
ANTHROPIC_API_KEY=your_key_here
```

## Run

```bash
python app.py
```

Opens a Gradio web interface at `http://localhost:7860`

## Usage

1. Paste a YouTube URL
2. Click "Generate Content"
3. Browse tabs for different post formats
4. Use copy buttons or export all as Markdown
5. History saves all generations for later access
