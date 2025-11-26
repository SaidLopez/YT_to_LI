import os
from dotenv import load_dotenv
from google.genai import Client, types

load_dotenv()

PROMPTS = {
    "text_post": """You are a LinkedIn content expert.

Given this video transcript, create a LinkedIn post that:
- Starts with a strong hook (first line gets the click)
- Extracts 3-5 key insights
- Ends with a CTA or question
- Uses short paragraphs and line breaks
- Tone: conversational, not salesy, make it very simple and conversational, don't use sentences like "Here's the kicker" or "Most [x] fails because [y]"

Transcript:
{transcript}""",

    "carousel": """You are a LinkedIn carousel content expert.

Given this video transcript, create a carousel script with:
- Slide 1: Hook/Title slide (attention-grabbing headline)
- Slides 2-7: One key insight per slide with supporting detail
- Final slide: Summary + CTA

Format each slide as:
[Slide X]
Headline: ...
Body: ...

Keep text concise - carousels need to be scannable.

Transcript:
{transcript}""",

    "clip_suggestions": """You are a video editor identifying viral-worthy moments.

Given this video transcript with timestamps, identify 3-5 segments worth clipping for short-form content (30-60 seconds each).

For each clip suggest:
- Start timestamp
- End timestamp (estimate ~30-60 sec duration)
- Why it's clip-worthy (hook, insight, quotable moment)
- Suggested caption for the clip

Transcript with timestamps:
{transcript}""",

    "thread_post": """You are a LinkedIn content expert specializing in list posts.

Given this video transcript, create a numbered takeaways post:
- Start with a hook line introducing the topic
- List 5-10 numbered takeaways (one insight per number)
- Each takeaway should be 1-2 sentences max
- End with a question or CTA
- Use emojis sparingly for visual breaks

Transcript:
{transcript}""",

    "hot_take": """You are a LinkedIn thought leader known for bold perspectives.

Given this video transcript, create a "hot take" post that:
- Identifies a controversial or contrarian angle from the content
- Starts with a bold, attention-grabbing statement
- Backs it up with reasoning from the transcript
- Invites debate/discussion
- Tone: confident but not arrogant

The goal is to spark engagement through a fresh perspective, not to be inflammatory.

Transcript:
{transcript}"""
}


def get_ai_client():
    openai_key = os.getenv('OPENAI_API_KEY')
    anthropic_key = os.getenv('ANTHROPIC_API_KEY')
    gemini_key = os.getenv('GEMINI_API_KEY')

    if openai_key:
        from openai import OpenAI
        return ('openai', OpenAI(api_key=openai_key))
    elif anthropic_key:
        import anthropic
        return ('anthropic', anthropic.Anthropic(api_key=anthropic_key))
    elif gemini_key:
        
        
        return ('gemini', Client(api_key=gemini_key))
    else:
        raise ValueError("No API key found. Set OPENAI_API_KEY, ANTHROPIC_API_KEY, or GOOGLE_API_KEY in .env")


def generate_content(transcript_data: dict, content_type: str) -> str:
    client_type, client = get_ai_client()
    
    if content_type == "clip_suggestions":
        transcript_text = "\n".join(
            f"[{seg['start']:.1f}s] {seg['text']}" 
            for seg in transcript_data.get('segments', [])[:500]
        )
        if not transcript_text:
            transcript_text = transcript_data['transcript']
    else:
        transcript_text = transcript_data['transcript']
    
    if len(transcript_text) > 15000:
        transcript_text = transcript_text[:15000] + "... [truncated]"

    prompt = PROMPTS[content_type].format(transcript=transcript_text)

    if client_type == 'openai':
        response = client.chat.completions.create(
            model="gpt-4o-mini",
            messages=[{"role": "user", "content": prompt}],
            max_tokens=2000,
            temperature=0.7
        )
        return response.choices[0].message.content
    elif client_type == 'anthropic':
        response = client.messages.create(
            model="claude-3-haiku-20240307",
            max_tokens=2000,
            messages=[{"role": "user", "content": prompt}]
        )
        return response.content[0].text
    else:
        response = client.models.generate_content(
            model = "gemini-2.5-pro", #Only works in thinking mode
            contents=prompt,
    #         config=types.GenerateContentConfig(
    #     thinking_config=types.ThinkingConfig(thinking_budget=0) # Disables thinking
    # ), 
        )
        return response.text


def generate_all_content(transcript_data: dict) -> dict:
    results = {}
    for content_type in PROMPTS.keys():
        try:
            results[content_type] = generate_content(transcript_data, content_type)
        except Exception as e:
            results[content_type] = f"Error generating {content_type}: {str(e)}"
    return results
