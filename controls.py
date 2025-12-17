from ctypes import cast, POINTER
from comtypes import CLSCTX_ALL
from pycaw.pycaw import AudioUtilities, IAudioEndpointVolume
import pyautogui
import time
import tempfile
import os
from AppOpener import open as app_open

# --- VOLUME CONTROL ---
def set_volume(level):
    try:
        devices = AudioUtilities.GetSpeakers()
        interface = devices.Activate(IAudioEndpointVolume._iid_, CLSCTX_ALL, None)
        volume = cast(interface, POINTER(IAudioEndpointVolume))
        scalar = max(0.0, min(1.0, level / 100))
        volume.SetMasterVolumeLevelScalar(scalar, None)
        return True
    except:
        return False

# --- SCREENSHOT ---
def take_screenshot(filename="screenshot.png"):
    try:
        screenshot = pyautogui.screenshot()
        # Create a temporary file path
        temp_dir = tempfile.gettempdir()
        temp_path = os.path.join(temp_dir, filename)
        screenshot.save(temp_path)
        return temp_path
    except:
        return None

# --- NEW: SPOTIFY CONTROLS ---

def play_on_spotify(song_name):
    """
    Opens Spotify, searches, and double-confirms selection to ensure playback.
    """
    try:
        # 1. Open App
        app_open("spotify", match_closest=True, throw_error=True)
        time.sleep(3) # Give it time to load full UI
        
        # 2. Search
        pyautogui.hotkey('ctrl', 'l')
        time.sleep(0.5)
        
        print(f"Typing: {song_name}")
        pyautogui.write(song_name, interval=0.05)
        time.sleep(2.0) # Wait for results
        
        # 3. Select & Play Sequence
        pyautogui.press('enter') # Submit search
        time.sleep(1.0)
        
        pyautogui.press('tab')   # Move focus to first result
        time.sleep(0.5)
        
        pyautogui.press('enter') # Select the song
        time.sleep(0.5)
        
        pyautogui.press('enter') # <--- THE EXTRA ENTER (Activates/Plays it)
        
        return True
    except Exception as e:
        print(f"Spotify Error: {e}")
        return False

# --- NEW: MEDIA & APP CONTROLS ---
def media_control(command):
    """
    Controls global media (Spotify, YouTube, VLC) using dedicated keys.
    """
    if command == "pause" or command == "stop":
        pyautogui.press('playpause')
    elif command == "next":
        pyautogui.press('nexttrack')
    elif command == "previous":
        pyautogui.press('prevtrack')
    return True

def type_text(text):
    """Types text into whatever app is currently open"""
    pyautogui.write(text, interval=0.05)
    return True

def press_key(key_name):
    """Presses a specific key (e.g., 'enter', 'esc', 'space')"""
    pyautogui.press(key_name)
    return True