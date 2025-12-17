import os
import time
import threading
import queue
import ollama
from ultralytics import YOLO
from AppOpener import open as app_open
import PIL.Image

# --- GUI IMPORT ---
from gui import JarvisGUI 

# --- MODULE IMPORTS ---
from speak import speak_text, stop_speaking
from ears import listen
from controls import (
    set_volume, take_screenshot, play_on_spotify, 
    media_control, type_text, press_key
)
from config import (
    FAST_MODEL, SMART_MODEL, VISION_MODEL, 
    SYSTEM_INSTRUCTION, WAKE_WORD
)
import memory
import coder

# --- AI FUNCTIONS ---

def choose_brain(user_input):
    simple_triggers = ["open", "play", "stop", "volume", "type", "screenshot", "exit"]
    if any(t in user_input.lower() for t in simple_triggers): 
        return FAST_MODEL
    return SMART_MODEL

def ask_local_ai(user_text, gui):
    """Thinking logic with Memory"""
    gui.update_status("THINKING...", "green")
    
    model = choose_brain(user_text)
    
    # 1. Build Context from Memory
    user_data = memory.get_user_data_string()
    recent_chat = memory.get_chat_history(limit=5)
    
    system_prompt = f"{SYSTEM_INSTRUCTION}\n{user_data}"
    
    messages = [{'role': 'system', 'content': system_prompt}] + recent_chat + [{'role': 'user', 'content': user_text}]
    
    try:
        response = ollama.chat(model=model, messages=messages)
        reply = response['message']['content']
        # Clean DeepSeek thinking tags
        if "<think>" in reply: 
            reply = reply.split("</think>")[-1].strip()
        
        # 2. Save to Memory
        memory.add_chat_history('user', user_text)
        memory.add_chat_history('assistant', reply)
        
        return reply
    except ollama.ResponseError as e:
        gui.add_message("System", f"Brain offline: {e.error}")
        return "Brain offline."
    except Exception as e:
        gui.add_message("System", f"An unexpected error occurred: {e}")
        return "An unexpected error occurred."

def execute_command(response_text, gui):
    """Executes PC commands"""
    text = response_text.strip()
    
    command_map = {
        "COMMAND_PLAY_SPOTIFY:": lambda song: play_on_spotify(song),
        "COMMAND_OPEN:": lambda app: app_open(app, match_closest=True, throw_error=True),
        "COMMAND_MEDIA:": lambda action: media_control(action.lower()),
        "COMMAND_VOL:": lambda vol: set_volume(int(vol)),
    }

    for command, function in command_map.items():
        if command in text:
            param = text.split(":", 1)[1].strip()
            try:
                gui.add_message("System", f"Executing {command.replace(':', '')} with parameter {param}")
                function(param)
                return True
            except Exception as e:
                gui.add_message("System", f"Error executing {command}: {e}")
                return True

    if "COMMAND_AnalyzeScreen" in text:
        gui.update_status("ANALYZING VISION...", "purple")
        path = take_screenshot("vision_input.png")
        if path:
            try:
                res = ollama.chat(model=VISION_MODEL, messages=[{'role':'user','content':'Describe screen','images':[path]}])
                desc = res['message']['content']
                gui.add_message("Jarvis", desc)
                speak_text(desc)
            except ollama.ResponseError as e:
                gui.add_message("System", f"Vision Error: {e.error}")
            except Exception as e:
                gui.add_message("System", f"An unexpected vision error occurred: {e}")
        return True

    if "COMMAND_CODE:" in text:
        instruction = text.split(":", 1)[1].strip()
        gui.add_message("System", "Initializing Coding Agent...")
        # Run in separate thread to not block UI
        threading.Thread(target=coder.start_coding_session, args=(instruction, gui)).start()
        return True
        
    return False

# --- INPUT HANDLING ---

def audio_listener(input_queue):
    """Runs in background, listens for voice, puts in queue"""
    while True:
        text = listen()
        if text:
            input_queue.put(("voice", text))

def jarvis_logic_thread(gui, input_queue):
    speak_text("Interface loaded. Systems online.")
    gui.add_message("System", "Online. Waiting for command...")
    
    # Start the listener thread
    threading.Thread(target=audio_listener, args=(input_queue,), daemon=True).start()
    
    while True:
        try:
            # 1. WAIT FOR INPUT (Blocking, but efficient)
            gui.update_status("IDLE", "cyan")
            source, user_input = input_queue.get()
            
            gui.update_status("PROCESSING...", "orange")

            user_input_lower = user_input.lower()

            # 2. WAKE WORD LOGIC
            clean_input = user_input_lower
            
            if source == "voice" and WAKE_WORD:
                if WAKE_WORD.lower() not in user_input_lower:
                     # Ignore voice if no wake word (unless conversation mode active - optional)
                     continue
                clean_input = user_input_lower.replace(WAKE_WORD.lower(), "").strip()
            
            # If input is empty after removing wake word
            if not clean_input:
                continue

            # 3. SHOW MESSAGE
            gui.add_message("You", clean_input)

            # Check for stop/exit
            if clean_input in ["stop", "exit", "shutdown"]:
                stop_speaking()
                if clean_input == "stop":
                    continue # Just stop audio
                speak_text("Goodbye.")
                gui.destroy()
                break

            # 4. THINK
            ai_reply = ask_local_ai(clean_input, gui)
            
            # 5. ACT
            was_command = execute_command(ai_reply, gui)
            
            if not was_command:
                gui.add_message("Jarvis", ai_reply)
                speak_text(ai_reply)

        except Exception as e:
            print(f"Error in loop: {e}")
            gui.add_message("System", f"An error occurred: {e}. Retrying...")

# --- LAUNCHER ---

if __name__ == "__main__":
    # Create the communication queue
    input_q = queue.Queue()
    
    # Initialize the GUI
    # We pass the thread function so the button can trigger it
    app = JarvisGUI(
        start_callback=lambda: jarvis_logic_thread(app, input_q),
        input_queue=input_q,
        stop_callback=stop_speaking
    )
    app.mainloop()