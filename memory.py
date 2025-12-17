import json
import os
from config import SYSTEM_INSTRUCTION

MEMORY_FILE = "jarvis_memory.json"

def load_memory():
    """Loads the memory file if it exists, otherwise returns default structure."""
    if os.path.exists(MEMORY_FILE):
        try:
            with open(MEMORY_FILE, "r") as f:
                return json.load(f)
        except:
            return {"user_data": {}, "chat_history": []}
    return {"user_data": {}, "chat_history": []}

def save_memory(memory_data):
    """Saves the memory data to the JSON file."""
    try:
        with open(MEMORY_FILE, "w") as f:
            json.dump(memory_data, f, indent=4)
    except Exception as e:
        print(f"Error saving memory: {e}")

def add_chat_history(role, content):
    """Adds a message to the persistent chat history."""
    memory = load_memory()
    
    # Limit history to last 50 messages to keep file size manageable
    history = memory.get("chat_history", [])
    history.append({"role": role, "content": content})
    if len(history) > 50:
        history = history[-50:]
    
    memory["chat_history"] = history
    save_memory(memory)

def get_chat_history(limit=5):
    """Returns the last N messages for context."""
    memory = load_memory()
    return memory.get("chat_history", [])[-limit:]

def remember_fact(key, value):
    """Stores a specific fact about the user."""
    memory = load_memory()
    if "user_data" not in memory:
        memory["user_data"] = {}
    
    memory["user_data"][key] = value
    save_memory(memory)

def get_user_data_string():
    """Formats user data for the system prompt."""
    memory = load_memory()
    data = memory.get("user_data", {})
    if not data:
        return ""
    
    fact_string = "KNOWN FACTS:\n"
    for k, v in data.items():
        fact_string += f"- {k}: {v}\n"
    return fact_string
