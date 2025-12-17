# --- main.py ---
FAST_MODEL = "llama3.2"
SMART_MODEL = "deepseek-r1"
VISION_MODEL = "moondream"
WAKE_WORD = None

SYSTEM_INSTRUCTION = """
You are Jarvis.
COMMANDS: COMMAND_OPEN:[app], COMMAND_SITE:[url], COMMAND_PLAY_SPOTIFY:[song], 
COMMAND_MEDIA:[action], COMMAND_TYPE:[text], COMMAND_VOL:[0-100], 
COMMAND_AnalyzeScreen, COMMAND_CODE:[instruction]
RULES: Autocorrect spelling. Be brief.
"""

# --- speak.py ---
VOICE = "en-GB-RyanNeural"
OUTPUT_FILE = "response.mp3"

# --- ears.py ---
MODEL_SIZE = "small"
DEVICE = "cpu"
COMPUTE_TYPE = "int8"
MIC_INDEX = None # Use default system microphone
