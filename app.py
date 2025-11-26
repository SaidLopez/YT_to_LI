import gradio as gr
import json
from transcript import get_transcript
from ai_transform import generate_all_content, PROMPTS
from storage import save_all_generations, get_history, get_generation_by_video


def process_video(url: str, progress=gr.Progress()):
    if not url:
        return ["Please enter a YouTube URL"] * 5 + [""]
    
    try:
        progress(0.1, desc="Extracting transcript...")
        transcript_data = get_transcript(url)
        
        progress(0.3, desc="Generating content...")
        results = generate_all_content(transcript_data)
        
        progress(0.9, desc="Saving to history...")
        save_all_generations(
            transcript_data['video_id'],
            transcript_data['title'],
            url,
            results
        )
        
        progress(1.0, desc="Done!")
        
        return [
            results.get('text_post', 'Error'),
            results.get('carousel', 'Error'),
            results.get('clip_suggestions', 'Error'),
            results.get('thread_post', 'Error'),
            results.get('hot_take', 'Error'),
            transcript_data['transcript'][:2000] + "..." if len(transcript_data['transcript']) > 2000 else transcript_data['transcript']
        ]
    except Exception as e:
        error_msg = f"Error: {str(e)}"
        return [error_msg] * 5 + [error_msg]


def export_all(text_post, carousel, clips, thread, hot_take):
    content = f"""# LinkedIn Content Export

## Text Post
{text_post}

---

## Carousel Script
{carousel}

---

## Clip Suggestions
{clips}

---

## Thread/List Post
{thread}

---

## Hot Take
{hot_take}
"""
    return content


def load_from_history(video_id):
    if not video_id:
        return [""] * 5
    results = get_generation_by_video(video_id)
    return [
        results.get('text_post', ''),
        results.get('carousel', ''),
        results.get('clip_suggestions', ''),
        results.get('thread_post', ''),
        results.get('hot_take', '')
    ]


def refresh_history():
    history = get_history(20)
    choices = [(f"{h['title'][:50]}... ({h['date'][:10]})", h['video_id']) for h in history]
    return gr.Dropdown(choices=choices, value=None)


with gr.Blocks(title="YouTube to LinkedIn Content") as app:
    gr.Markdown("# YouTube to LinkedIn Content Generator")
    gr.Markdown("Transform any YouTube video into multiple LinkedIn post formats")
    
    with gr.Row():
        url_input = gr.Textbox(
            label="YouTube URL",
            placeholder="https://www.youtube.com/watch?v=...",
            scale=4
        )
        generate_btn = gr.Button("Generate Content", variant="primary", scale=1)
    
    with gr.Tabs():
        with gr.Tab("Text Post"):
            text_post_output = gr.Textbox(
                label="LinkedIn Text Post",
                lines=15
            )

        with gr.Tab("Carousel"):
            carousel_output = gr.Textbox(
                label="Carousel Script (slide-by-slide)",
                lines=15
            )

        with gr.Tab("Clip Suggestions"):
            clips_output = gr.Textbox(
                label="Short-form Clip Suggestions",
                lines=15
            )

        with gr.Tab("Thread/List"):
            thread_output = gr.Textbox(
                label="Numbered Takeaways Post",
                lines=15
            )

        with gr.Tab("Hot Take"):
            hot_take_output = gr.Textbox(
                label="Controversial Angle Post",
                lines=15
            )

        with gr.Tab("Transcript"):
            transcript_output = gr.Textbox(
                label="Video Transcript (preview)",
                lines=15
            )
    
    with gr.Row():
        export_btn = gr.Button("Export All as Markdown")
        export_output = gr.File(label="Download")
    
    with gr.Accordion("History", open=False):
        with gr.Row():
            history_dropdown = gr.Dropdown(
                label="Previous Generations",
                choices=[],
                scale=4
            )
            refresh_btn = gr.Button("Refresh", scale=1)
            load_btn = gr.Button("Load", scale=1)
    
    generate_btn.click(
        fn=process_video,
        inputs=[url_input],
        outputs=[text_post_output, carousel_output, clips_output, 
                 thread_output, hot_take_output, transcript_output]
    )
    
    def save_export(text_post, carousel, clips, thread, hot_take):
        content = export_all(text_post, carousel, clips, thread, hot_take)
        filepath = "linkedin_content_export.md"
        with open(filepath, 'w') as f:
            f.write(content)
        return filepath
    
    export_btn.click(
        fn=save_export,
        inputs=[text_post_output, carousel_output, clips_output, 
                thread_output, hot_take_output],
        outputs=[export_output]
    )
    
    refresh_btn.click(fn=refresh_history, outputs=[history_dropdown])
    
    load_btn.click(
        fn=load_from_history,
        inputs=[history_dropdown],
        outputs=[text_post_output, carousel_output, clips_output, 
                 thread_output, hot_take_output]
    )
    
    app.load(fn=refresh_history, outputs=[history_dropdown])


if __name__ == "__main__":
    app.launch()
