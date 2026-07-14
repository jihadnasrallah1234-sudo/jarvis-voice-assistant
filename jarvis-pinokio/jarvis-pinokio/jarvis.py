import os
import time
import threading
import queue
import tkinter as tk
from tkinter import font as tkfont

import speech_recognition as sr
import pyttsx3

try:
    import anthropic
except ImportError:
    anthropic = None

WAKE_WORD = "jarvis"
API_KEY = os.environ.get("ANTHROPIC_API_KEY", "")
MODEL = "claude-sonnet-4-6"

SYSTEM_PROMPT = (
    "Tu es JARVIS, un assistant vocal inspire de celui d'Iron Man. "
    "Reponds en francais quebecois informel, de facon concise (2-4 phrases max). "
    "Sois utile, direct, un peu pince-sans-rire. N'utilise jamais de markdown."
)


class Jarvis:
    def __init__(self):
        self.recognizer = sr.Recognizer()
        self.mic = sr.Microphone()
        self.tts = pyttsx3.init()
        self.tts.setProperty("rate", 175)
        self.client = anthropic.Anthropic(api_key=API_KEY) if (anthropic and API_KEY) else None
        self.history = []
        self.gui_queue = queue.Queue()
        self.root = None

        # Calibrate mic once at startup
        with self.mic as source:
            self.recognizer.adjust_for_ambient_noise(source, duration=1)

    def speak(self, text):
        self.tts.say(text)
        self.tts.runAndWait()

    def ask_claude(self, user_text):
        if not self.client:
            return "Ma cle API n'est pas configuree. Ajoute ANTHROPIC_API_KEY dans tes variables d'environnement."
        self.history.append({"role": "user", "content": user_text})
        try:
            resp = self.client.messages.create(
                model=MODEL,
                max_tokens=400,
                system=SYSTEM_PROMPT,
                messages=self.history[-10:],
            )
            reply = "".join(block.text for block in resp.content if block.type == "text").strip()
            if not reply:
                reply = "J'ai rien recu de clair, desole."
            self.history.append({"role": "assistant", "content": reply})
            return reply
        except Exception as e:
            return "Erreur de connexion au noyau: " + str(e)

    def listen_once(self, timeout=None, phrase_time_limit=None):
        with self.mic as source:
            try:
                audio = self.recognizer.listen(source, timeout=timeout, phrase_time_limit=phrase_time_limit)
            except sr.WaitTimeoutError:
                return None
        try:
            text = self.recognizer.recognize_google(audio, language="fr-FR")
            return text
        except (sr.UnknownValueError, sr.RequestError):
            return None

    def wake_word_loop(self):
        print("JARVIS en veille... dis 'Jarvis' pour l'activer. (Ctrl+C pour quitter)")
        while True:
            text = self.listen_once(timeout=None, phrase_time_limit=4)
            if text:
                print("[entendu] " + text)
                if WAKE_WORD in text.lower():
                    self.trigger_popup()

    def trigger_popup(self):
        self.gui_queue.put("show")
        self.speak("Oui, j'ecoute.")
        command = self.listen_once(timeout=6, phrase_time_limit=8)
        if not command:
            self.gui_queue.put(("update", "Je n'ai rien entendu, patron."))
            self.speak("Je n'ai rien entendu, patron.")
            time.sleep(2)
            self.gui_queue.put("hide")
            return
        self.gui_queue.put(("update", "Toi: " + command))
        reply = self.ask_claude(command)
        self.gui_queue.put(("update", "JARVIS: " + reply))
        self.speak(reply)
        time.sleep(3)
        self.gui_queue.put("hide")

    # ---- GUI ----
    def build_gui(self):
        self.root = tk.Tk()
        self.root.attributes("-fullscreen", True)
        self.root.attributes("-topmost", True)
        self.root.configure(bg="#050a0d")
        self.root.withdraw()

        big_font = tkfont.Font(family="Consolas", size=40, weight="bold")
        small_font = tkfont.Font(family="Consolas", size=20)

        self.title_label = tk.Label(self.root, text="J A R V I S", font=big_font, fg="#4fd8e8", bg="#050a0d")
        self.title_label.pack(pady=(120, 40))

        self.status_label = tk.Label(
            self.root, text="", font=small_font, fg="#ffb454", bg="#050a0d",
            wraplength=1000, justify="center"
        )
        self.status_label.pack(pady=20)

        hint = tk.Label(self.root, text="[ Echap pour fermer ]", font=("Consolas", 12), fg="#1c5e66", bg="#050a0d")
        hint.pack(side="bottom", pady=30)

        self.root.bind("<Escape>", lambda e: self.root.withdraw())
        self.poll_queue()
        self.root.mainloop()

    def poll_queue(self):
        try:
            while True:
                item = self.gui_queue.get_nowait()
                if item == "show":
                    self.status_label.config(text="")
                    self.root.deiconify()
                elif item == "hide":
                    self.root.withdraw()
                elif isinstance(item, tuple) and item[0] == "update":
                    self.status_label.config(text=item[1])
        except queue.Empty:
            pass
        self.root.after(150, self.poll_queue)

    def run(self):
        listener_thread = threading.Thread(target=self.wake_word_loop, daemon=True)
        listener_thread.start()
        self.build_gui()


if __name__ == "__main__":
    if not API_KEY:
        print("ATTENTION: variable ANTHROPIC_API_KEY non definie. Definis-la avant de lancer le script.")
    jarvis = Jarvis()
    jarvis.run()
