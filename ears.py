import sys
import os

# --- CRITICAL FIX FOR WINDOWS ---
sys.stdout.reconfigure(encoding='utf-8')

import speech_recognition as sr
from faster_whisper import WhisperModel
from config import MODEL_SIZE, DEVICE, COMPUTE_TYPE, MIC_INDEX

print(f"Loading Whisper Model ({MODEL_SIZE})...")

try:
    model = WhisperModel(MODEL_SIZE, device=DEVICE, compute_type=COMPUTE_TYPE)
    print("Whisper Model Loaded!")
except Exception as e:
    print(f"CRITICAL ERROR loading model: {e}")
    sys.exit(1)

recognizer = sr.Recognizer()
recognizer.energy_threshold = 300
recognizer.dynamic_energy_threshold = True

def listen():
    """Records audio and uses local Whisper AI to transcribe it."""
    
    source = None
    try:
        if MIC_INDEX is not None:
            try:
                source = sr.Microphone(device_index=MIC_INDEX)
            except Exception as e:
                print(f"Warning: Could not use mic index {MIC_INDEX} ({e}). Using default.")
                source = sr.Microphone()
        else:
            source = sr.Microphone()
    except Exception as e:
        print(f"CRITICAL: No microphone found. {e}")
        return ""

    try:
        with source:
            print("\nListening...")
            
            try:
                recognizer.adjust_for_ambient_noise(source, duration=0.5)
                recognizer.pause_threshold = 0.8 
            except:
                pass 
            
            # Listen indefinitely until sound is heard
            audio = recognizer.listen(source, timeout=None, phrase_time_limit=None)
            
            temp_wav = "temp_audio.wav"
            with open(temp_wav, "wb") as f:
                f.write(audio.get_wav_data())

            # --- THE FIX FOR HINDI/URDU CONFUSION ---
            prompt = "Hello, Namaste. Mera naam hai." 

            segments, info = model.transcribe(
                temp_wav, 
                beam_size=7, 
                vad_filter=True,
                vad_parameters=dict(min_silence_duration_ms=500),
                initial_prompt=prompt, 
                language="hi" 
            )

            result_text = " ".join([segment.text for segment in segments]).strip()
            
            if os.path.exists(temp_wav):
                os.remove(temp_wav)
            
            # --- HALLUCINATION FILTER ---
            hallucinations = [
                "you", "thank you", "thanks for watching", 
                "subtitles by", "amara.org", "copyright", 
                "subscribe", "like and subscribe"
            ]
            
            if not result_text or result_text.lower().strip() in hallucinations:
                return ""

            if result_text:
                print(f"Detected: {result_text}")
                return result_text
            
            return ""

    except AttributeError:
        # Catches the 'NoneType' object has no attribute 'close' error if mic init fails deeply
        print("Microphone error: Device not ready.")
        return ""
    except sr.WaitTimeoutError:
        return ""
    except Exception as e:
        print(f"Error during listening: {e}")
        return ""

if __name__ == "__main__":
    while True:
        text = listen()
        if text and "exit" in text.lower():
            break