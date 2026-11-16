import os
import sys
import asyncio
import subprocess
import edge_tts
import imageio_ffmpeg
from PIL import Image, ImageDraw, ImageFont

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
OUTPUT_DIR = os.path.join(BASE_DIR, "output")
TEMP_DIR = os.path.join(BASE_DIR, "temp_segments")
os.makedirs(OUTPUT_DIR, exist_ok=True)
os.makedirs(TEMP_DIR, exist_ok=True)

FFMPEG_EXE = imageio_ffmpeg.get_ffmpeg_exe()

def get_font(size, bold=True):
    font_names = ["arialbd.ttf", "arial.ttf"] if bold else ["arial.ttf", "arialbd.ttf"]
    for f in font_names:
        try:
            return ImageFont.truetype(f, size)
        except:
            pass
    return ImageFont.load_default()

def wrap_text(text, max_chars=34):
    words = text.split()
    lines = []
    current_line = []
    for w in words:
        current_line.append(w)
        if len(" ".join(current_line)) > max_chars:
            lines.append(" ".join(current_line))
            current_line = []
    if current_line:
        lines.append(" ".join(current_line))
    return lines

def create_scene_card(
    category_title,
    badge_label,
    badge_color,
    main_text,
    footer_text,
    output_image_path,
    accent_glow=(255, 215, 0)
):
    width, height = 1080, 1920
    # Dark obsidian modern background
    img = Image.new("RGB", (width, height), color=(12, 15, 24))
    draw = ImageDraw.Draw(img)

    # Ambient glow borders
    draw.rectangle([(20, 20), (width - 20, height - 20)], outline=(35, 45, 70), width=4)
    draw.rectangle([(30, 30), (width - 30, height - 30)], outline=(25, 32, 50), width=2)

    # Top Header Banner
    draw.rounded_rectangle([(60, 60), (width - 60, 190)], radius=20, fill=(18, 23, 38), outline=accent_glow, width=2)
    font_top = get_font(42, bold=True)
    draw.text((width // 2, 125), category_title, fill=(245, 245, 255), font=font_top, anchor="mm")

    # Center Badge (e.g. FACT #1, VIRAL HOOK, etc.)
    badge_y = 380
    font_badge = get_font(44, bold=True)
    bbox = draw.textbbox((width // 2, badge_y), badge_label, font=font_badge, anchor="mm")
    pad_x, pad_y = 35, 18
    draw.rounded_rectangle(
        [(bbox[0] - pad_x, bbox[1] - pad_y), (bbox[2] + pad_x, bbox[3] + pad_y)],
        radius=25,
        fill=badge_color
    )
    # Badge text color: dark for gold/cyan, white for dark badges
    b_text_color = (10, 10, 15) if badge_color in [(255, 215, 0), (0, 240, 255), (0, 255, 170)] else (255, 255, 255)
    draw.text((width // 2, badge_y), badge_label, fill=b_text_color, font=font_badge, anchor="mm")

    # Main Content Glass Card
    card_y1 = 520
    card_y2 = 1450
    draw.rounded_rectangle(
        [(70, card_y1), (width - 70, card_y2)],
        radius=35,
        fill=(20, 26, 42),
        outline=(50, 65, 100),
        width=3
    )

    # Render Main Text (Large, High Contrast, Centered)
    font_main = get_font(56, bold=True)
    lines = wrap_text(main_text, max_chars=28)
    line_spacing = 78
    total_text_h = len(lines) * line_spacing
    start_y = card_y1 + ((card_y2 - card_y1) // 2) - (total_text_h // 2)

    for i, line in enumerate(lines):
        y = start_y + (i * line_spacing)
        # Highlight alternate lines with bright gold / white
        line_color = (255, 255, 255) if i % 2 == 0 else (255, 235, 120)
        draw.text((width // 2, y), line, fill=line_color, font=font_main, anchor="mm")

    # Bottom Teaser / CTA Card
    font_footer = get_font(38, bold=True)
    draw.rounded_rectangle(
        [(70, 1600), (width - 70, 1780)],
        radius=28,
        fill=(220, 35, 60),
        outline=(255, 90, 110),
        width=3
    )
    draw.text((width // 2, 1690), footer_text, fill=(255, 255, 255), font=font_footer, anchor="mm")

    img.save(output_image_path, quality=95)
    return output_image_path

async def generate_speech(text, output_audio_path, voice="en-US-ChristopherNeural"):
    communicate = edge_tts.Communicate(text, voice, rate="+7%")
    await communicate.save(output_audio_path)

def get_audio_duration(audio_path):
    cmd = [FFMPEG_EXE, "-i", audio_path]
    result = subprocess.run(cmd, stderr=subprocess.PIPE, stdout=subprocess.PIPE, text=True)
    for line in result.stderr.splitlines():
        if "Duration:" in line:
            time_str = line.split("Duration:")[1].split(",")[0].strip()
            h, m, s = time_str.split(":")
            return float(h) * 3600 + float(m) * 60 + float(s)
    return 4.0

def build_scene_segment(image_path, audio_path, output_segment_path):
    duration = get_audio_duration(audio_path)
    cmd = [
        FFMPEG_EXE, "-y",
        "-loop", "1",
        "-i", image_path,
        "-i", audio_path,
        "-c:v", "libx264",
        "-t", str(duration + 0.25),
        "-pix_fmt", "yuv420p",
        "-vf", "scale=1080:1920",
        "-c:a", "aac",
        "-b:a", "192k",
        "-shortest",
        output_segment_path
    ]
    subprocess.run(cmd, capture_output=True, check=True)
    return output_segment_path

def build_dynamic_short(fact_data, voice="en-US-ChristopherNeural"):
    """
    Renders a multi-scene dynamic YouTube Short (5 scenes)
    Scene 0: Viral Hook
    Scene 1: Fact #1
    Scene 2: Fact #2
    Scene 3: Fact #3
    Scene 4: Call to Action Outro
    """
    category = fact_data.get("category", "🧠 MIND SECRETS")
    hook = fact_data["hook"]
    points = fact_data["points"]
    outro = fact_data["outro"]

    scenes_spec = [
        {
            "badge": "⚠️ WARNING: MIND TRICK",
            "badge_color": (255, 60, 60),
            "accent": (255, 75, 75),
            "text": hook,
            "footer": "WAIT TILL THE LAST ONE... ⏳",
            "audio_text": hook
        },
        {
            "badge": "⚡ FACT #1",
            "badge_color": (255, 215, 0),
            "accent": (255, 215, 0),
            "text": points[0],
            "footer": "NEXT FACT IS SHOCKING 🤯",
            "audio_text": f"Fact number one. {points[0]}"
        },
        {
            "badge": "🔥 FACT #2",
            "badge_color": (0, 240, 255),
            "accent": (0, 240, 255),
            "text": points[1],
            "footer": "ARE YOU READY FOR FACT #3? ⏳",
            "audio_text": f"Fact number two. {points[1]}"
        },
        {
            "badge": "💥 FACT #3 (CRITICAL)",
            "badge_color": (255, 45, 120),
            "accent": (255, 45, 120),
            "text": points[2],
            "footer": "DID YOU KNOW THIS? 💭",
            "audio_text": f"And fact number three. {points[2]}"
        },
        {
            "badge": "🔔 SUBSCRIBE FOR DAILY SECRETS",
            "badge_color": (0, 255, 170),
            "accent": (0, 255, 170),
            "text": outro,
            "footer": "DROP A COMMENT BELOW 👇",
            "audio_text": outro
        }
    ]

    segment_files = []
    print(f"🎬 [1/3] Generating {len(scenes_spec)} dynamic visual scenes & voiceovers...")

    for idx, sc in enumerate(scenes_spec):
        img_path = os.path.join(TEMP_DIR, f"scene_{idx}.png")
        aud_path = os.path.join(TEMP_DIR, f"scene_{idx}.mp3")
        seg_path = os.path.join(TEMP_DIR, f"seg_{idx}.mp4")

        # 1. Render Card Image
        create_scene_card(
            category_title=category,
            badge_label=sc["badge"],
            badge_color=sc["badge_color"],
            main_text=sc["text"],
            footer_text=sc["footer"],
            output_image_path=img_path,
            accent_glow=sc["accent"]
        )

        # 2. Render Audio
        asyncio.run(generate_speech(sc["audio_text"], aud_path, voice=voice))

        # 3. Render MP4 segment
        build_scene_segment(img_path, aud_path, seg_path)
        segment_files.append(seg_path)
        print(f"   Scene {idx+1}/{len(scenes_spec)} ready.")

    # Concat all segments into final video
    print("🎬 [2/3] Stitching scenes into high-retention 1080x1920 Short...")
    concat_list_file = os.path.join(TEMP_DIR, "concat_list.txt")
    with open(concat_list_file, "w", encoding="utf-8") as f:
        for seg in segment_files:
            # Format: file 'C:/path/to/file'
            clean_path = seg.replace("\\", "/")
            f.write(f"file '{clean_path}'\n")

    final_video = os.path.join(OUTPUT_DIR, "viral_psychology_short.mp4")

    concat_cmd = [
        FFMPEG_EXE, "-y",
        "-f", "concat",
        "-safe", "0",
        "-i", concat_list_file,
        "-c", "copy",
        final_video
    ]
    subprocess.run(concat_cmd, capture_output=True, check=True)

    print(f" [3/3] Dynamic Multi-Scene Short successfully generated at:\n{final_video}")

    # Cleanup temporary segment files
    try:
        for seg in segment_files:
            if os.path.exists(seg): os.remove(seg)
        for idx in range(len(scenes_spec)):
            i_p = os.path.join(TEMP_DIR, f"scene_{idx}.png")
            a_p = os.path.join(TEMP_DIR, f"scene_{idx}.mp3")
            if os.path.exists(i_p): os.remove(i_p)
            if os.path.exists(a_p): os.remove(a_p)
        if os.path.exists(concat_list_file): os.remove(concat_list_file)
    except Exception as e:
        print(f"Notice: cleanup warning: {e}")

    return final_video

# Backward compatibility alias
build_full_short = build_dynamic_short
