import subprocess
import difflib
import speech_recognition as sr
import os

# ==============================
# APP LINKS (DEEP LINK SYSTEM)
# ==============================

APP_LINKS = {
    "youtube": "https://www.youtube.com",
    "yt": "https://www.youtube.com",
    "yt music": "https://music.youtube.com",
    "youtube music": "https://music.youtube.com",
    "instagram": "https://www.instagram.com",
    "insta": "https://www.instagram.com",
    "whatsapp": "whatsapp://",
    "chrome": "https://www.google.com",
}

# ==============================
# FUZZY MATCH
# ==============================

def find_best_match(query):
    query = query.lower()
    keys = list(APP_LINKS.keys())

    match = difflib.get_close_matches(query, keys, n=1, cutoff=0.4)

    if match:
        return match[0]

    # fallback: partial match
    for key in keys:
        if key in query:
            return key

    return None

# ==============================
# OPEN APP
# ==============================
def open_app(query):
    clean = query.replace("open", "").strip().lower()

    print("Cleaned:", clean)

    # 1️⃣ exact match first (strong match)
    if clean in APP_LINKS:
        link = APP_LINKS[clean]

        print("Opening (exact):", clean)

        subprocess.run([
            "am", "start",
            "-a", "android.intent.action.VIEW",
            "-d", link
        ])

        speak("all set")
        return True

    # 2️⃣ fuzzy match (controlled)
    best = None
    for app in APP_LINKS:
        if clean == app:
            best = app
            break
        if clean in app:
            best = app

    if best:
        link = APP_LINKS[best]

        print("Opening (match):", best)

        subprocess.run([
            "am", "start",
            "-a", "android.intent.action.VIEW",
            "-d", link
        ])

        speak("all set")
        return True

    speak("app not found")
    return False

# ==============================
# SPEAK
# ==============================

def speak(text):
    subprocess.run(["termux-tts-speak", text])

# ==============================
# listen
# ==============================
def listen():
    print("⊂((・▽・))⊃ Listening...")

    try:
        result = subprocess.run(
            ["termux-speech-to-text"],
            capture_output=True,
            text=True
        )

        text = result.stdout.strip()
        print("Heard:", text)
        return text.lower()

    except Exception as e:
        print("Speech error:", e)
        return ""

# ==============================
# CORE LOGIC
# ==============================
def process(cmd):
    cmd = cmd.lower()

    print("Raw:", cmd)

    # 🔥 GLOBAL STOP COMMAND
    if "stop" in cmd or "sleep now" in cmd or "shutdown" in cmd:
        speak("shutting down, bye bye")
        return "STOP"

    if "open" in cmd:
        speak("got it")
        open_app(cmd)
        return

    elif "search" in cmd:
        speak("got it")

        query = cmd.replace("search", "").strip()

        subprocess.run([
            "am", "start",
            "-a", "android.intent.action.VIEW",
            "-d", f"https://www.google.com/search?q={query}"
        ])

        speak("done")
        return

    elif "who are you" in cmd:
        speak("shadow")
        return

    else:
        speak("cannot perform that")

# ==============================
# MAIN
# ==============================
def main():
    print("Shadow ready...")

    while True:
        cmd = listen()

        if not cmd or "error_no_match" in cmd:
            print("No valid speech")
            continue

        result = process(cmd)

        # 🔥 emergency stop
        if result == "STOP":
            break

        # sleep system
        speak("should sleep now")
        answer = listen()

        if not answer:
            continue

        if "yes" in answer or "yup" in answer:
            speak("shutting down, bye bye")
            break

        elif "no" in answer:
            speak("continuing")

        elif "stop" in answer:
            speak("shutting down")
            break

if __name__ == "__main__":
    main()
