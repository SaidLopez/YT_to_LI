import subprocess
import json
import re


def extract_video_id(url: str) -> str:
    patterns = [
        r'(?:v=|\/)([0-9A-Za-z_-]{11}).*',
        r'(?:youtu\.be\/)([0-9A-Za-z_-]{11})',
    ]
    for pattern in patterns:
        match = re.search(pattern, url)
        if match:
            return match.group(1)
    raise ValueError("Invalid YouTube URL")


def get_transcript(url: str) -> dict:
    import os
    import glob

    video_id = extract_video_id(url)

    cmd = [
        'yt-dlp',
        '--skip-download',
        '--write-auto-sub',
        '--write-sub',
        '--sub-lang', 'en',
        '--sub-format', 'json3',
        '-o', f'temp_{video_id}',
        '--print', '%(title)s',
        '--print', '%(duration)s',
        url
    ]

    result = subprocess.run(cmd, capture_output=True, text=True)
    lines = result.stdout.strip().split('\n')
    title = lines[0] if lines else "Unknown"
    duration = int(lines[1]) if len(lines) > 1 and lines[1].isdigit() else 0

    subtitle_files = glob.glob(f"temp_{video_id}*.json3")
    if not subtitle_files:
        subtitle_files = glob.glob(f"temp_{video_id}*.en.json3")

    transcript_text = ""
    segments = []

    if subtitle_files:
        subtitle_file = subtitle_files[0]
        try:
            with open(subtitle_file, 'r', encoding='utf-8') as f:
                data = json.load(f)
                for event in data.get('events', []):
                    if 'segs' in event:
                        start_time = event.get('tStartMs', 0) / 1000
                        text = ''.join(seg.get('utf8', '') for seg in event['segs'])
                        text = text.strip()
                        if text:
                            segments.append({'start': start_time, 'text': text})
                            transcript_text += text + " "

            os.remove(subtitle_file)
        except Exception as e:
            print(f"Error parsing JSON3 subtitle: {e}")

    if not transcript_text:
        cmd_fallback = [
            'yt-dlp',
            '--skip-download',
            '--write-auto-sub',
            '--write-sub',
            '--sub-lang', 'en',
            '--sub-format', 'vtt',
            '-o', f'temp_{video_id}',
            url
        ]
        subprocess.run(cmd_fallback, capture_output=True, text=True)

        vtt_files = glob.glob(f"temp_{video_id}*.vtt")
        if not vtt_files:
            vtt_files = glob.glob(f"temp_{video_id}*.en.vtt")

        if vtt_files:
            vtt_file = vtt_files[0]
            try:
                transcript_text, segments = parse_vtt(vtt_file)
                os.remove(vtt_file)
            except Exception as e:
                print(f"Error parsing VTT subtitle: {e}")
                raise Exception("Could not extract transcript. Video may not have captions.")
        else:
            raise Exception("Could not extract transcript. Video may not have captions.")

    return {
        'title': title,
        'duration': duration,
        'transcript': transcript_text.strip(),
        'segments': segments,
        'video_id': video_id
    }


def parse_vtt(filepath: str) -> tuple:
    with open(filepath, 'r', encoding='utf-8') as f:
        content = f.read()
    
    segments = []
    lines = content.split('\n')
    current_time = 0
    current_text = []
    
    time_pattern = r'(\d{2}):(\d{2}):(\d{2})\.(\d{3})'
    
    for line in lines:
        time_match = re.search(time_pattern, line)
        if time_match:
            h, m, s, ms = map(int, time_match.groups())
            current_time = h * 3600 + m * 60 + s + ms / 1000
        elif line.strip() and not line.startswith('WEBVTT') and '-->' not in line:
            clean_line = re.sub(r'<[^>]+>', '', line).strip()
            if clean_line:
                segments.append({'start': current_time, 'text': clean_line})
    
    full_text = ' '.join(seg['text'] for seg in segments)
    return full_text, segments


def format_timestamp(seconds: float) -> str:
    h = int(seconds // 3600)
    m = int((seconds % 3600) // 60)
    s = int(seconds % 60)
    if h > 0:
        return f"{h}:{m:02d}:{s:02d}"
    return f"{m}:{s:02d}"
