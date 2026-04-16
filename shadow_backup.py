import subprocess
import difflib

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
    clean = query.replace("open", "").strip()

    app = find_best_match(clean)

    if app:
        link = APP_LINKS[app]

        print("Opening:", app)

        subprocess.run([
            "am", "start",
            "-a", "android.intent.action.VIEW",
            "-d", link
        ])

        speak("all set")
        return True

    speak("cannot perform that right now")
    return False

# ==============================
# SPEAK
# ==============================

def speak(text):
    subprocess.run(["termux-tts-speak", text])

# ==============================
# CORE LOGIC
# ==============================

def process(cmd):
    cmd = cmd.lower()

    if "open" in cmd:
        speak("got it")
        open_app(cmd)

    elif "search" in cmd:
        speak("got it")
        query = cmd.replace("search", "").strip()

        subprocess.run([
            "am", "start",
            "-a", "android.intent.action.VIEW",
            "-d", f"https://www.google.com/search?q={query}"
        ])

        speak("done")

    elif "who are you" in cmd:
        speak("shadow")

    else:
        speak("cannot perform that")

# ==============================
# MAIN
# ==============================

def main():
    print("Shadow ready...")

    cmd = input("Say command: ")
    print("Heard:", cmd)

    process(cmd)

    speak("shutting down")

if __name__ == "__main__":
    main()
