import subprocess
import re

subprocess.run(["termux-tts-speak", ""])

def normalize(text):
    text = text.lower().strip()
    text = text.replace("shut down", "shutdown")
    return text

VALID_ACTIONS = ["open", "launch", "search", "call", "sleep", "shutdown"]

def is_valid_command(text):
    if not text:
        return None

    words = text.lower().split()

    # must start with "shadow"
    if len(words) < 2 or words[0] != "shadow":
        return None

    # second word must be action
    action = words[1]
    if action not in VALID_ACTIONS:
        return None

    # return cleaned command (remove "shadow")
    return " ".join(words[1:])

def speak(text):
    subprocess.Popen(["termux-tts-speak", text])

def listen():
    print("⊂((・▽・))⊃ Listening...")

    try:
        result = subprocess.run(
            ["termux-speech-to-text"],
            capture_output=True,
            text=True
        )
        text = normalize(result.stdout)

        # FAST FILTER (before anything else)
        if not text or "shadow" not in text:
            return None

        if not text or "error no match" in text:
            return ""

        if len(text.split()) == 1 and text in ["open"]:
            return ""

        if "stop" in text or "shutdown" in text:
            return "stop"

        print("Heard:", text)
        cmd = is_valid_command(text)
        if not cmd:
            return None

        print("Command:", cmd)
        return cmd

    except Exception as e:
        print("Speech error:", e)
        return ""

def run_cmd(cmd):
    try:
        result = subprocess.run(cmd, capture_output=True, text=True)
        out = ((result.stdout or "") + "\n" + (result.stderr or "")).lower()

        if "unable to resolve intent" in out:
            return False
        if "activity not started" in out:
            return False

        print(out.strip())
        return True

    except Exception as e:
        print("Command failed:", e)
        return False

def launch_attempts(attempts):
    for cmd in attempts:
        if run_cmd(cmd):
            return True
    return False

def open_app(cmd):
    clean = normalize(cmd)
    clean = clean.replace("open ", "", 1).strip()
    clean = clean.replace("launch ", "", 1).strip()

    if not clean:
        speak("say app name")
        return False

    aliases_map = {
        "yt": "youtube",
        "yt music": "youtube music",
        "youtube song": "youtube music",
        "insta": "instagram",
        "ig": "instagram",
        "call app": "phone",
        "dial": "phone",
        "sms app": "messages",
     }

    clean = aliases_map.get(clean, clean)

    routes = [
        ("youtube music", [
            ["-c", "android.intent.category.LAUNCHER", "1"],
            ["am", "start", "-a", "android.intent.action.VIEW", "-d", "https://music.youtube.com"],
        ]),
        ("youtube", [
            ["-c", "android.intent.category.LAUNCHER", "1"],
            ["am", "start", "-a", "android.intent.action.VIEW", "-d", "https://www.youtube.com"],
        ]),
        ("instagram", [
            ["-c", "android.intent.category.LAUNCHER", "1"],
            ["am", "start", "-a", "android.intent.action.VIEW", "-d", "https://www.instagram.com"],
        ]),
        ("whatsapp", [
            ["-c", "android.intent.category.LAUNCHER", "1"],
            ["am", "start", "-n", "com.whatsapp/.Main"],
        ]),
        ("chrome", [
            ["-c", "android.intent.category.LAUNCHER", "1"],
            ["am", "start", "-n", "com.android.chrome/com.google.android.apps.chrome.Main"],
            ["am", "start", "-a", "android.intent.action.VIEW", "-d", "https://www.google.com"],
        ]),
        ("chatgpt", [
            ["-c", "android.intent.category.LAUNCHER", "1"],
            ["am", "start", "-a", "android.intent.action.VIEW", "-d", "https://chat.openai.com"],
        ]),
        ("pinterest", [
            ["-c", "android.intent.category.LAUNCHER", "1"],
            ["am", "start", "-a", "android.intent.action.VIEW", "-d", "https://www.pinterest.com"],
        ]),
        ("settings", [
            ["am", "start", "-a", "android.settings.SETTINGS"],
        ]),
        ("camera", [
            ["am", "start", "-a", "android.media.action.IMAGE_CAPTURE"],
        ]),
        ("phone", [
            ["am", "start", "-a", "android.intent.action.DIAL"],
        ]),
        ("dialer", [
            ["am", "start", "-a", "android.intent.action.DIAL"],
        ]),
        ("call", [
            ["am", "start", "-a", "android.intent.action.DIAL"],
        ]),
        ("messages", [
            ["am", "start", "-a", "android.intent.action.SENDTO", "-d", "sms:"],
        ]),
        ("sms", [
            ["am", "start", "-a", "android.intent.action.SENDTO", "-d", "sms:"],
        ]),
        ("google", [
            ["am", "start", "-a", "android.intent.action.VIEW", "-d", "https://www.google.com"],
        ]),
        ("maps", [
            ["am", "start", "-a", "android.intent.action.VIEW", "-d", "geo:0,0?q="],
        ]),
    ]

    for alias, attempts in routes:
        if clean == alias or clean.startswith(alias + " ") or alias in clean:
            print("Opening:", alias)
            if launch_attempts(attempts):
                speak("all set")
                return True
            speak("app not found")
            return False

    speak("app not found")
    return False

def process(cmd):
    cmd = normalize(cmd)
    print("Raw:", cmd)

    if "cancel" in cmd:
        speak("stopped")
        return "DONE"

    if not cmd:
        return None

    if "stop" in cmd or "sleep now" in cmd or "shutdown" in cmd:
        return "STOP"

    if cmd.startswith("open") or cmd.startswith("launch"):
        ok = open_app(cmd)

        if ok:
            speak("done")
            return "DONE"
        else:
            speak("app not found")
            return "FAIL"

    if cmd.startswith("search "):
        speak("got it")
        query = cmd.replace("search", "", 1).strip()

    if cmd.strip() in ["stop", "shutdown", "sleep"]:
        return "STOP"

        if query:
            run_cmd([
                "am", "start",
                "-a", "android.intent.action.VIEW",
                "-d", f"https://www.google.com/search?q={query}"
            ])
            speak("done")
            return "DONE"
        else:
            speak("say what to search")
            return "FAIL"

    if "who are you" in cmd:
        speak("shadow")
        return "DONE"

    speak("cannot perform that")
    return "FAIL"

def main():
    print("⊂((・▽・))⊃ Shadow ready...")

    while True:
        cmd = listen()

        if not cmd:
            continue

        result = process(cmd)

        if result == "STOP":
            speak("shutting down, bye bye")
            break

if __name__ == "__main__":
    main()
