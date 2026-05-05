import os
import speech_recognition as sr
from gtts import gTTS
import pygame
import tempfile
from dotenv import load_dotenv
from graph import graph

load_dotenv()

messages = []

# ── TEXT TO SPEECH ────────────────────────────────────────────────────────────
def speak(text: str):
    """Convert text to speech and play it"""
    try:
        short_text = text[:300] + "..." if len(text) > 300 else text
        tts = gTTS(text=short_text, lang="en", slow=False)
        with tempfile.NamedTemporaryFile(delete=False, suffix=".mp3") as f:
            temp_path = f.name
        tts.save(temp_path)
        pygame.mixer.init()
        pygame.mixer.music.load(temp_path)
        pygame.mixer.music.play()
        while pygame.mixer.music.get_busy():
            pygame.time.Clock().tick(10)
        pygame.mixer.music.unload()
        os.unlink(temp_path)
    except Exception as e:
        print(f"⚠️  TTS error: {e}")

# ── SPEECH TO TEXT ────────────────────────────────────────────────────────────
def listen() -> str:
    """Listen from microphone and return text"""
    r = sr.Recognizer()
    with sr.Microphone() as source:
        print("\n🎤 Listening... (speak now)")
        r.adjust_for_ambient_noise(source, duration=0.5)
        r.pause_threshold = 2
        try:
            audio = r.listen(source, timeout=10)
            print("⏳ Processing speech...")
            text = r.recognize_google(audio)
            print(f"🗣️  You said: {text}")
            return text
        except sr.WaitTimeoutError:
            print("⚠️  No speech detected.")
            return ""
        except sr.UnknownValueError:
            print("⚠️  Could not understand audio.")
            return ""
        except Exception as e:
            print(f"⚠️  Error: {e}")
            return ""

# ── AGENT ─────────────────────────────────────────────────────────────────────
def run_agent(user_input: str):
    """Run the vibe coder agent with the user input"""
    messages.append({"role": "user", "content": user_input})
    print("\n🤖 Vibe Coder is working...\n")

    final_response = ""

    for event in graph.stream({"messages": messages}, stream_mode="values"):
        if "messages" in event:
            last = event["messages"][-1]
            if hasattr(last, "content") and last.content:
                if hasattr(last, "type") and last.type == "tool":
                    print(f"🔧 Tool Output: {last.content}\n")
                elif not hasattr(last, "tool_call_id"):
                    final_response = last.content
                    print(f"🤖 Assistant: {last.content}\n")

    # Update message history
    if event.get("messages"):
        messages.clear()
        messages.extend([
            {"role": m.type if hasattr(m, "type") else "assistant", "content": m.content}
            for m in event["messages"]
            if hasattr(m, "content") and m.content
        ])

    return final_response

# ── MAIN ──────────────────────────────────────────────────────────────────────
def main():
    print("=" * 55)
    print("🤖 Vibe Coder — AI Coding Assistant with Voice")
    print("=" * 55)
    print("Commands:")
    print("  'voice' — switch to voice input mode")
    print("  'text'  — switch to text input mode")
    print("  'exit'  — quit\n")

    welcome = "Hey! I'm Vibe Coder, your AI coding assistant. Tell me what to build!"
    print(f"🤖 Assistant: {welcome}\n")
    speak(welcome)

    mode = "text"

    while True:
        if mode == "text":
            user_input = input("You (text): ").strip()

            if user_input.lower() == "exit":
                speak("Goodbye! Happy coding!")
                print("👋 Goodbye!")
                break

            if user_input.lower() == "voice":
                mode = "voice"
                print("🎤 Switched to voice mode! Say 'switch to text' to go back.\n")
                speak("Switched to voice mode!")
                continue

            if not user_input:
                continue

        else:  # voice mode
            user_input = listen()

            if not user_input:
                continue

            if "switch to text" in user_input.lower():
                mode = "text"
                print("⌨️  Switched to text mode!\n")
                speak("Switched to text mode!")
                continue

            if "exit" in user_input.lower():
                speak("Goodbye! Happy coding!")
                print("👋 Goodbye!")
                break

        response = run_agent(user_input)
        if response:
            speak(response)

if __name__ == "__main__":
    main()