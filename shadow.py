import subprocess
import difflib

def open_via_link(query):
    for app, link in APP_LINKS.items():
        if app in query:
            print("🌐 Opening:", app)

            subprocess.run([
                "am", "start",
                "-a", "android.intent.action.VIEW",
                "-d", link
            ])

            return True

    return False

APP_LINKS = {
    # GOOGLE APPS
    "youtube": "https://www.youtube.com",
    "yt music": "https://music.youtube.com",
    "youtube music": "https://music.youtube.com",
    "gmail": "googlegmail://",
    "google": "https://www.google.com",
    "maps": "geo:0,0?q=",
    "gpay": "tez://upi/",
    "meet": "https://meet.google.com",
    "docs": "https://docs.google.com",
    "drive": "https://drive.google.com",
    "photos": "https://photos.google.com",
    "calendar": "content://com.android.calendar/time/",

    # SOCIAL
    "instagram": "https://www.instagram.com",
    "whatsapp": "whatsapp://",
    "telegram": "tg://",
    "discord": "discord://",

    # BROWSER
    "chrome": "https://www.google.com",

    # PRODUCTIVITY
    "notion": "notion://",
    "obsidian": "obsidian://",

    # LEARNING
    "udemy": "udemy://",

    # SYSTEM
    "camera": "android.media.action.IMAGE_CAPTURE",
    "phone": "tel:",
    "messages": "sms:",
    "settings": "android.settings.SETTINGS",
}

# -------------------------
# OPEN APP
# ------------------------
def open_app(query):
    print("🔍 Raw:", query)

    query = query.lower().replace("open", "").strip()
    print("🧠 Cleaned:", query)

    for app, link in APP_LINKS.items():
        if app in query:
            print("🚀 Opening:", app)

            subprocess.run([
                "am", "start",
                "-a", "android.intent.action.VIEW",
                "-d", link
            ])

            speak("All set")
            return True

    print("❌ App not found")
    speak("Cannot perform that right now")
    return False


# -------------------------
# SPEAK
# -------------------------
def speak(text):
    subprocess.run(["termux-tts-speak", text])


# -------------------------
# CORE LOGIC
# -------------------------
def process(cmd, app):
    cmd = cmd.lower()

    if "open" in cmd:
        speak("Got it")
        open_app(cmd)

    elif "search" in cmd:
        speak("Got it")

        query = cmd.replace("search", "").strip()

        subprocess.run([
            "am", "start",
            "-a", "android.intent.action.VIEW",
            "-d", f"https://www.google.com/search?q={query}"
        ])

        speak("Done")

    elif "who are you" in cmd:
        speak("Shadow")

    else:
        speak("Cannot perform that")



# -------------------------
# MAIN
# -------------------------
def sleep_cycle():
    speak("should sleep now? <(￣︶￣)>")
    ans = listen().strip().lower()

    if ans in ["yes", "yup", "yeah", "y"]:
        speak("^________^ bye byee")
        return True
    return False


def main():
    print("Shadow ready...")

    while True:
        cmd = listen()
        process(cmd)

        if sleep_cycle():
            break
