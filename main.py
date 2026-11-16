import os
import sys
import json
import random
from generator import build_dynamic_short, OUTPUT_DIR
from uploader import upload_short

CONFIG_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "config.json")

def load_config():
    if os.path.exists(CONFIG_FILE):
        try:
            with open(CONFIG_FILE, "r", encoding="utf-8") as f:
                return json.load(f)
        except:
            pass
    return {"language": "en", "default_privacy": "public", "category_id": "27"}

# USA HIGH-CPM VIRAL CONTENT DATABASE (English)
# Niches: Dark Psychology, Future AI Tech, Wealth & Mindset Secrets
USA_VIRAL_DATABASE = [
    {
        "category": "🧠 DARK PSYCHOLOGY",
        "title": "3 Dark Psychology Tricks Used On You Daily",
        "hook": "99% of people have no idea these 3 psychological tricks are being used on them every single day!",
        "points": [
            "If someone looks at your lips during a conversation, they are either deeply attracted to you, or subtly trying to control the frame.",
            "When someone speaks too fast, their subconscious is in panic mode trying to hide an insecurity or a lie.",
            "Silence is the most brutal power move. If someone insults you, stay silent and stare at their forehead. They will collapse inside."
        ],
        "outro": "Which of these tricks shocked you the most? Subscribe for daily secrets!",
        "tags": ["Shorts", "DarkPsychology", "PsychologyFacts", "MindTricks", "HumanBehavior", "Manipulation", "ViralFacts"],
        "category_id": "27"
    },
    {
        "category": "⚡ FUTURE AI & TECH",
        "title": "3 Insane AI Tools That Feel Illegal To Know",
        "hook": "These 3 mind-blowing AI technologies will replace millions of jobs faster than anyone expects!",
        "points": [
            "AI humanoid robots can now learn physical chores simply by watching a single 30-second YouTube video.",
            "Brain-computer neural interfaces have successfully allowed paralyzed individuals to type words at 90 words per minute using only thought.",
            "Autonomous AI agents are now writing and deploying entire software companies with zero human programmers involved."
        ],
        "outro": "Are you excited or terrified for the future? Drop your thoughts below and subscribe!",
        "tags": ["Shorts", "AITechnology", "ArtificialIntelligence", "TechNews", "FutureTech", "Robotics", "ViralTech"],
        "category_id": "28"
    },
    {
        "category": "💰 WEALTH & POWER",
        "title": "3 Brutal Money Secrets The 1% Never Tell You",
        "hook": "Here are 3 ruthless financial rules the wealthiest 1% teach their children that school will never mention!",
        "points": [
            "The poor trade their hours for money, the middle class trade stress for salary, but the ultra-wealthy buy assets that print cash while they sleep.",
            "Inflation is a quiet tax designed to punish people who save currency instead of owning productive real estate and equities.",
            "Your network is literally your net worth. If you spend time with 4 broke people with victim mindsets, you are guaranteed to become the fifth."
        ],
        "outro": "Which money rule do you live by? Subscribe to level up your mindset daily!",
        "tags": ["Shorts", "MoneyMindset", "WealthSecrets", "FinancialFreedom", "BillionaireHabits", "Investing", "Motivation"],
        "category_id": "27"
    },
    {
        "category": "👁️ HUMAN BEHAVIOR",
        "title": "3 Uncomfortable Truths About Human Behavior",
        "hook": "If you master these 3 psychological truths, nobody will ever be able to manipulate you again!",
        "points": [
            "People do not care about your success until your success somehow benefits them directly.",
            "When someone gossips to you about others behind their back, they are doing the exact same thing about you when you leave the room.",
            "The person who cares the least in any relationship or negotiation will always hold the ultimate power."
        ],
        "outro": "Drop a '100' in the comments if you agree, and subscribe for daily truths!",
        "tags": ["Shorts", "PsychologyFacts", "LifeLessons", "Mindset", "HumanNature", "SelfImprovement", "Stoicism"],
        "category_id": "27"
    },
    {
        "category": "🕵️ MYSTERY & FACTS",
        "title": "3 Creepy Science Facts That Keep Scientists Awake",
        "hook": "These 3 terrifying scientific discoveries prove that our universe is much stranger than we think!",
        "points": [
            "Over 80 percent of our planet's deep oceans remain completely unexplored, containing unknown colossal lifeforms.",
            "Quantum physics proved that particles change their physical behavior simply because a conscious observer looks at them.",
            "There are rogue black holes drifting silently across deep space right now at millions of miles per hour."
        ],
        "outro": "Which fact gave you chills? Comment below and subscribe for more mind-bending science!",
        "tags": ["Shorts", "ScienceFacts", "UniverseMysteries", "SpaceFacts", "QuantumPhysics", "Unexplained", "ViralScience"],
        "category_id": "28"
    }
]

# HINDI VIRAL CONTENT DATABASE (Alternative for Indian Audience)
HINDI_VIRAL_DATABASE = [
    {
        "category": "🧠 DARK PSYCHOLOGY (HINDI)",
        "title": "3 Dark Psychological Facts",
        "hook": "Duniya ke 99% log ye sach nahi jaante!",
        "points": [
            "Agar koi baat karte waqt idhar-udhar dekhe, toh wo aapse sach chupa raha hai.",
            "Research kehti hai: Jo sabse zyada advice dete hain, unki life mein sabse zyada issues hote hain.",
            "Jab aap kisi ko shiddat se yaad karte hain, aksar wo bhi aapke baare mein soch raha hota hai."
        ],
        "outro": "Aapko konsa fact sach laga? Comment karein aur subscribe karein!",
        "tags": ["Shorts", "PsychologyFactsInHindi", "HumanBehavior", "FactsInHindi", "Psychology", "Viral"],
        "category_id": "27"
    }
]

def generate_youtube_seo(item):
    """
    Generates high-CTR Title, Description, and Tags designed to rank
    and trigger the YouTube Shorts viral recommendation algorithm.
    """
    title = f"{item['title']} 🧠 #Shorts"
    
    description = (
        f"{item['hook']}\n\n"
        f"📌 Key Highlights in this Short:\n"
        f"0:00 - The Untold Secret\n"
        f"0:08 - Fact #1 Revealed\n"
        f"0:16 - Fact #2 Critical Truth\n"
        f"0:24 - Fact #3 The Most Shocking\n"
        f"0:30 - Final Takeaway\n\n"
        f"🔔 Subscribe to our channel for daily high-impact psychology, tech, and mindset secrets!\n\n"
        f"⚠️ Disclaimer: Educational and informational content designed for analytical learning under Fair Use guidelines.\n\n"
        f"{' '.join(['#' + t for t in item['tags']])} #Shorts #Viral"
    )

    tags = item.get("tags", ["Shorts", "PsychologyFacts", "Trending"])
    return title, description, tags

def run_daily_pipeline(auto_upload=False, lang="en"):
    print("=" * 65)
    print("🎬 STARTING YOUTUBE SHORTS AUTOMATION ENGINE")
    print(f"🌍 Target Market: {'USA (High Earning CPM)' if lang == 'en' else 'India'}")
    print("=" * 65)

    # 1. Select Viral Database
    db = USA_VIRAL_DATABASE if lang == "en" else HINDI_VIRAL_DATABASE
    item = random.choice(db)
    print(f"📌 Category: {item['category']}")
    print(f"📌 Topic: {item['title']}")

    # 2. Pick Voice
    voice = "en-US-ChristopherNeural" if lang == "en" else "hi-IN-MadhurNeural"

    # 3. Generate Multi-Scene Dynamic Short
    video_path = build_dynamic_short(item, voice=voice)
    if not video_path:
        print("❌ Video generation failed.")
        return

    # 4. Generate SEO Metadata
    seo_title, seo_description, seo_tags = generate_youtube_seo(item)

    # 5. Auto-Upload to YouTube
    if auto_upload:
        cfg = load_config()
        privacy = cfg.get("default_privacy", "public")
        cat_id = item.get("category_id", cfg.get("category_id", "27"))
        print(f"\n🚀 Starting YouTube Auto-Upload ({privacy})...")
        upload_short(
            file_path=video_path,
            title=seo_title,
            description=seo_description,
            tags=seo_tags,
            privacy_status=privacy,
            category_id=cat_id
        )
    else:
        print("\nℹ️  Video ready on disk! (YouTube upload skipped because auto_upload=False)")
        print(f"File path: {video_path}")
        print(f"Optimized Title: {seo_title}")

if __name__ == "__main__":
    cfg = load_config()
    should_upload = "--upload" in sys.argv
    if "--hindi" in sys.argv:
        target_lang = "hi"
    elif "--english" in sys.argv:
        target_lang = "en"
    else:
        target_lang = cfg.get("language", "en")

    run_daily_pipeline(auto_upload=should_upload, lang=target_lang)
