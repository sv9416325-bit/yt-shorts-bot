import os
import sys
import random
from generator import build_full_short, OUTPUT_DIR
from uploader import upload_short

# Viral Dark Psychology Hooks and Facts Library
VIRAL_DATABASE = [
    {
        "title": "3 Dark Psychological Facts",
        "hook": "Duniya ke 99% log ye sach nahi jaante!",
        "points": [
            "Agar koi baat karte waqt idhar-udhar dekhe, toh wo aapse sach chupa raha hai.",
            "Research kehti hai: Jo sabse zyada advice dete hain, unki life mein sabse zyada issues hote hain.",
            "Jab aap kisi ko shiddat se yaad karte hain, aksar wo bhi aapke baare mein soch raha hota hai."
        ],
        "outro": "Aapko konsa fact sach laga? Comment karein!"
    },
    {
        "title": "Human Brain Secrets",
        "hook": "Aapke dimaag ke 3 aise sach jo aapko hila denge!",
        "points": [
            "Jab koi aapko ignore karta hai, toh brain mein physical chot jaisa dard hota hai.",
            "Sone se pehle jiska chehra dhyan mein aata hai, wahi aapke dukh ya khushi ki wajah hai.",
            "Log aapki baatein bhool sakte hain, par aapne unhe kaisa feel karwaya ye nahi bhoolte."
        ],
        "outro": "Follow & Subscribe for more psychological secrets!"
    },
    {
        "title": "Shocking Body Language Tricks",
        "hook": "Kisi ke mann ki baat janne ke 3 psychology tricks!",
        "points": [
            "Agar koi aapse baat karte waqt apne hath baandh le, toh wo aapke opinions se sehmat nahi hai.",
            "Aankhon ki putliyan 45% tak phail jaati hain jab hum kisi pasandida cheez ko dekhte hain.",
            "Muskaan ke waqt agar aankhon ke paas wrinkles na banein, toh muskaan nakli hai."
        ],
        "outro": "Comment your thoughts and subscribe now!"
    }
]

def run_daily_pipeline(auto_upload=False):
    print("=" * 60)
    print("🎬 STARTING YOUTUBE SHORTS AUTOMATION PIPELINE")
    print("=" * 60)

    # 1. Pick a viral topic
    item = random.choice(VIRAL_DATABASE)
    print(f"📌 Selected Viral Topic: {item['title']}")

    # 2. Generate Video
    video_path = build_full_short(item)
    if not video_path:
        print("❌ Video generation failed.")
        return

    print(f"\n Video successfully generated: {video_path}")

    # 3. Auto-Upload to YouTube
    if auto_upload:
        print("\n🚀 Starting YouTube Auto-Upload...")
        tags = ["Shorts", "PsychologyFacts", "HumanBehavior", "FactsInHindi", "Psychology", "Viral"]
        upload_short(
            file_path=video_path,
            title=f"{item['title']} 🧠",
            description=f"{item['hook']}\n\nLearn incredible psychology and human mind facts.",
            tags=tags,
            privacy_status="public" # or "unlisted"
        )
    else:
        print("\nℹ️  Video ready on disk! (YouTube upload skipped because auto_upload=False)")
        print(f"Check video here: {video_path}")

if __name__ == "__main__":
    # Set to True once client_secret.json is placed
    should_upload = "--upload" in sys.argv
    run_daily_pipeline(auto_upload=should_upload)
