import os
import json
import asyncio
import subprocess
import edge_tts
import imageio_ffmpeg
from PIL import Image, ImageDraw, ImageFont

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
OUTPUT_DIR = os.path.join(BASE_DIR, "output")
os.makedirs(OUTPUT_DIR, exist_ok=True)

FFMPEG_EXE = imageio_ffmpeg.get_ffmpeg_exe()

def create_fact_card_image(title, hook, points, outro, output_image_path):
    """
    Creates an ultra-sharp, viral-style 1080x1920 vertical card
    with dark aesthetic, glowing colors, and clear bold text.
    """
    width, height = 1080, 1920
    # Dark modern gradient-like base
    img = Image.new("RGB", (width, height), color=(12, 14, 20))
    draw = ImageDraw.Draw(img)

    # Decorative header banner
    draw.rectangle([(0, 0), (width, 220)], fill=(20, 24, 36))
    draw.rectangle([(0, 215), (width, 220)], fill=(255, 60, 60))

    try:
        # Standard system fonts on Windows
        font_header = ImageFont.truetype("arialbd.ttf", 52)
        font_sub = ImageFont.truetype("arialbd.ttf", 36)
        font_hook = ImageFont.truetype("arialbd.ttf", 46)
        font_point = ImageFont.truetype("arial.ttf", 38)
        font_point_bold = ImageFont.truetype("arialbd.ttf", 40)
    except:
        font_header = ImageFont.load_default()
        font_sub = font_header
        font_hook = font_header
        font_point = font_header
        font_point_bold = font_header

    # Channel / Category tag
    draw.text((width // 2, 80), "🧠 PSYCHOLOGICAL FACTS", fill=(255, 215, 0), font=font_header, anchor="mm")
    draw.text((width // 2, 160), "VIRAL MIND TRICKS & SECRETS", fill=(180, 190, 210), font=font_sub, anchor="mm")

    # Hook Card Box
    draw.rounded_rectangle([(60, 280), (width - 60, 480)], radius=25, fill=(28, 33, 50), outline=(255, 75, 75), width=3)
    
    # Split hook text if long
    draw.text((width // 2, 380), hook, fill=(255, 255, 255), font=font_hook, anchor="mm")

    # Render each fact point with a modern card look
    y_start = 540
    card_height = 280
    gap = 40

    for i, pt in enumerate(points):
        y1 = y_start + i * (card_height + gap)
        y2 = y1 + card_height
        
        # Card background
        draw.rounded_rectangle([(60, y1), (width - 60, y2)], radius=20, fill=(22, 26, 38), outline=(60, 80, 120), width=2)
        
        # Point label badge
        badge_text = f"FACT #{i+1}"
        draw.rounded_rectangle([(90, y1 + 25), (260, y1 + 75)], radius=12, fill=(255, 215, 0))
        draw.text((175, y1 + 50), badge_text, fill=(10, 10, 10), font=font_point_bold, anchor="mm")

        # Point content wrapping (split sentences if needed)
        # Simple wrap for demonstration
        words = pt.split()
        lines = []
        cur = []
        for w in words:
            cur.append(w)
            if len(" ".join(cur)) > 42:
                lines.append(" ".join(cur))
                cur = []
        if cur:
            lines.append(" ".join(cur))

        line_y = y1 + 105
        for line in lines[:3]:
            draw.text((95, line_y), line, fill=(235, 240, 250), font=font_point)
            line_y += 48

    # Bottom Call to Action
    draw.rounded_rectangle([(60, 1680), (width - 60, 1840)], radius=25, fill=(255, 40, 40))
    draw.text((width // 2, 1740), "🔔 SUBSCRIBE & SHARE", fill=(255, 255, 255), font=font_header, anchor="mm")
    draw.text((width // 2, 1800), outro, fill=(255, 230, 230), font=font_sub, anchor="mm")

    img.save(output_image_path, quality=95)
    print(f" Created visual slide: {output_image_path}")

async def generate_voiceover(text, output_audio_path):
    print(f"[1/4] Generating Hindi Voiceover (Edge-TTS)...")
    voice = "hi-IN-MadhurNeural"
    communicate = edge_tts.Communicate(text, voice, rate="+6%", pitch="+0Hz")
    await communicate.save(output_audio_path)
    print(f" Voiceover saved.")

def get_audio_duration(audio_path):
    cmd = [FFMPEG_EXE, "-i", audio_path]
    result = subprocess.run(cmd, stderr=subprocess.PIPE, stdout=subprocess.PIPE, text=True)
    for line in result.stderr.splitlines():
        if "Duration:" in line:
            time_str = line.split("Duration:")[1].split(",")[0].strip()
            h, m, s = time_str.split(":")
            return float(h) * 3600 + float(m) * 60 + float(s)
    return 30.0

def build_full_short(fact_data):
    # 1. Voiceover
    full_script = f"{fact_data['hook']} {' '.join(fact_data['points'])} {fact_data['outro']}"
    audio_file = os.path.join(OUTPUT_DIR, "voiceover.mp3")
    asyncio.run(generate_voiceover(full_script, audio_file))
    
    duration = get_audio_duration(audio_file)
    print(f"[2/4] Audio Length: {duration:.2f}s")

    # 2. Graphic Slide
    slide_file = os.path.join(OUTPUT_DIR, "slide.png")
    create_fact_card_image(
        title=fact_data['title'],
        hook=fact_data['hook'],
        points=fact_data['points'],
        outro=fact_data['outro'],
        output_image_path=slide_file
    )

    # 3. Compile MP4 with subtle slow zoom (Ken Burns effect) and music/audio
    output_video = os.path.join(OUTPUT_DIR, "viral_psychology_short.mp4")
    print(f"[3/4] Rendering 1080x1920 Short via FFmpeg...")

    cmd = [
        FFMPEG_EXE, "-y",
        "-loop", "1",
        "-i", slide_file,
        "-i", audio_file,
        "-c:v", "libx264",
        "-t", str(duration + 0.5),
        "-pix_fmt", "yuv420p",
        "-vf", "scale=1080:1920",
        "-c:a", "aac",
        "-b:a", "192k",
        "-shortest",
        output_video
    ]

    res = subprocess.run(cmd, capture_output=True, text=True)
    if res.returncode == 0:
        print(f"[4/4]  SUCCESS! Video created at:\n{output_video}")
        return output_video
    else:
        print(f"❌ FFmpeg error: {res.stderr}")
        return None

if __name__ == "__main__":
    sample_data = {
        "title": "Dark Psychological Facts",
        "hook": "Duniya ke 99% log ye sach nahi jaante!",
        "points": [
            "Agar koi baat karte waqt idhar-udhar dekhe, toh wo aapse sach chupa raha hai.",
            "Research kehti hai: Jo sabse zyada advice dete hain, unki life mein sabse zyada issues hote hain.",
            "Jab aap kisi ko shiddat se yaad karte hain, aksar wo bhi aapke baare mein soch raha hota hai."
        ],
        "outro": "Aapko konsa fact sach laga? Comment karein!"
    }
    build_full_short(sample_data)
