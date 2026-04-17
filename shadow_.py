import subprocess
import difflib
import speech_recognition as sr
import os
import re

import subprocess
import re

def normalize(text):
    text = text.lower().strip()
    text = re.sub(r"[^a-z0-9 ]+", " ", text)
    return " ".join(text.split())

def speak(text):
    subprocess.run(["termux-tts-speak", text])

def listen():
    print("⊂((・▽・))⊃ Listening...")

    try:
        result = subprocess.run(
            ["termux-speech-to-text"],
            capture_output=True,
            text=True
        )
        text = normalize(result.stdout)

        if not text or "error no match" in text:
            return ""

        print("Heard:", text)
        return text

    except Exception as e:
        print("Speech error:", e)
        return ""

def run_cmd(cmd):
    result = subprocess.run(cmd, capture_output=True, text=True)
    out = ((result.stdout or "") + "\n" + (result.stderr or "")).lower().strip()

    if out:
        print(out)

    if "unable to resolve intent" in out:
        return False
    if "activity not started" in out:
        return False
    if "error:" in out and "starting: intent" not in out:
        return False

    return True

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

    routes = [
        ("youtube music", [
            ["am", "start", "-a", "android.intent.action.VIEW", "-d", "https://music.youtube.com"],
            ["monkey", "-p", "com.google.android.apps.youtube.music", "-c", "android.intent.category.LAUNCHER", "1"],
        ]),
        ("youtube", [
            ["am", "start", "-a", "android.intent.action.VIEW", "-d", "https://www.youtube.com"],
            ["monkey", "-p", "com.google.android.youtube", "-c", "android.intent.category.LAUNCHER", "1"],
        ]),
        ("instagram", [
            ["am", "start", "-a", "android.intent.action.VIEW", "-d", "https://www.instagram.com", "-p", "com.instagram.android"],
            ["monkey", "-p", "com.instagram.android", "-c", "android.intent.category.LAUNCHER", "1"],
        ]),
        ("whatsapp", [
            ["am", "start", "-n", "com.whatsapp/.Main"],
            ["monkey", "-p", "com.whatsapp", "-c", "android.intent.category.LAUNCHER", "1"],
        ]),
        ("chrome", [
            ["am", "start", "-n", "com.android.chrome/com.google.android.apps.chrome.Main"],
            ["am", "start", "-a", "android.intent.action.VIEW", "-d", "https://www.google.com"],
            ["monkey", "-p", "com.android.chrome", "-c", "android.intent.category.LAUNCHER", "1"],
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

    if not cmd:
        return None

    if "stop" in cmd or "sleep now" in cmd or "shutdown" in cmd:
        return "STOP"

    if cmd.startswith("open ") or cmd.startswith("launch "):
        speak("got it")
        open_app(cmd)
        return "DONE"

    if cmd.startswith("search "):
        speak("got it")
        query = cmd.replace("search", "", 1).strip()

        if query:
            run_cmd([
                "am", "start",
                "-a", "android.intent.action.VIEW",
                "-d", f"https://www.google.com/search?q={query}"
            ])
            speak("done")
        else:
            speak("say what to search")
        return "DONE"

    if "who are you" in cmd:
        speak("shadow")
        return "DONE"

    speak("cannot perform that")
    return "DONE"

def ask_sleep():
    speak("should sleep now")

    for _ in range(2):
        ans = listen()

        if not ans:
            speak("say yes or no")
            continue

        if "stop" in ans or "sleep now" in ans or "shutdown" in ans:
            return True

        if "yes" in ans or "yup" in ans or "yeah" in ans:
            return True

        if "no" in ans:
            return False

    return False

def main():
    print("Shadow ready...")

    while True:
        cmd = listen()

        if not cmd:
            continue

        result = process(cmd)

        if result == "STOP":
            speak("shutting down, bye bye")
            break

        if ask_sleep():
            speak("shutting down, bye bye")
            break

if __name__ == "__main__":
    main()
