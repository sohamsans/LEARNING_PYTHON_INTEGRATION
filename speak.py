import edge_tts
import pygame
import asyncio
import os
import threading
from config import VOICE, OUTPUT_FILE

# Initialize Pygame Mixer (for playing audio)
pygame.mixer.init()

# Global event to control playback interruption
stop_event = threading.Event()

async def generate_audio(text):
    """Generates MP3 from text using Edge TTS"""
    communicate = edge_tts.Communicate(text, VOICE)
    await communicate.save(OUTPUT_FILE)

def stop_speaking():
    """Immediately stops audio playback."""
    stop_event.set()
    pygame.mixer.music.stop()

def speak_text(text):
    """Main function to be called from other scripts"""
    print(f"AI: {text}")
    
    # Reset the stop signal for the new sentence
    stop_event.clear()

    # 1. Generate the audio file
    try:
        asyncio.run(generate_audio(text))
    except Exception as e:
        print(f"Error generating audio: {e}")
        return

    # 2. Play the audio file
    try:
        pygame.mixer.music.load(OUTPUT_FILE)
        pygame.mixer.music.play()

        # Block execution while audio is playing (so it doesn't listen to itself)
        # BUT check for the stop signal constantly
        while pygame.mixer.music.get_busy():
            if stop_event.is_set():
                pygame.mixer.music.stop()
                break
            pygame.time.Clock().tick(10)
            
        # Unload the file so we can overwrite it next time
        pygame.mixer.music.unload()
        
    except Exception as e:
        print(f"Error playing audio: {e}")

    # Optional: Delete file after playing to keep folder clean
    # if os.path.exists(OUTPUT_FILE):
    #     os.remove(OUTPUT_FILE)

if __name__ == "__main__":
    speak_text("System systems are fully operational. I am ready.")