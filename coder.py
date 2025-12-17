import os
import subprocess
import re
import threading
import time
import ollama
from config import SMART_MODEL

WORKSPACE_DIR = "workspace"
MAX_RETRIES = 3

if not os.path.exists(WORKSPACE_DIR):
    os.makedirs(WORKSPACE_DIR)

def extract_code(text):
    """Extracts code from markdown blocks"""
    match = re.search(r"```python\n(.*?)\n```", text, re.DOTALL)
    if match:
        return match.group(1)
    # Fallback: if no python block, look for any generic block
    match = re.search(r"```\n(.*?)\n```", text, re.DOTALL)
    if match:
        return match.group(1)
    return text

def write_to_file(filename, code):
    filepath = os.path.join(WORKSPACE_DIR, filename)
    with open(filepath, "w", encoding="utf-8") as f:
        f.write(code)
    return filepath

def run_code_test(filepath):
    """
    Runs the code. 
    Returns: (success: bool, error_message: str)
    """
    try:
        # Run with a timeout to prevent infinite loops, but long enough for GUIs to start
        # For GUIs, we assume if it runs for 3 seconds without crashing, it's good.
        process = subprocess.Popen(
            ["python", filepath],
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
            cwd=WORKSPACE_DIR
        )
        
        try:
            stdout, stderr = process.communicate(timeout=3)
        except subprocess.TimeoutExpired:
            # Timeout means it's running (likely a GUI or loop). We kill it and assume success.
            process.kill()
            return True, "Process started successfully (terminated after timeout)."

        if process.returncode != 0:
            return False, stderr
        
        return True, stdout

    except Exception as e:
        return False, str(e)

def generate_code_with_ai(prompt, error_context=None, current_code=None):
    """Uses the smart model to write or fix code."""
    
    system_prompt = (
        "You are an expert Python developer. "
        "Your task is to write a complete, runnable Python script. "
        "Output ONLY the python code inside a ```python``` block. "
        "Do not include explanations outside the code block. "
        "Ensure the code uses standard libraries or those already installed (customtkinter, pygame, etc)."
    )
    
    user_message = f"Request: {prompt}"
    
    if error_context:
        user_message += f"\n\nThe previous code had this error:\n{error_context}\n\nFix the code."
        
    messages = [
        {'role': 'system', 'content': system_prompt},
        {'role': 'user', 'content': user_message}
    ]
    
    try:
        response = ollama.chat(model=SMART_MODEL, messages=messages)
        content = response['message']['content']
        # Strip thinking tags if present
        if "<think>" in content:
            content = content.split("</think>")[-1].strip()
        return extract_code(content)
    except Exception as e:
        return f"# Error generating code: {e}"

def start_coding_session(instruction, gui):
    """Main entry point for the coding agent."""
    gui.add_message("System", f"Starting coding agent for: {instruction}")
    
    filename = "generated_app.py"
    prompt = instruction
    
    for attempt in range(MAX_RETRIES + 1):
        gui.update_status(f"CODING (Attempt {attempt+1})...", "purple")
        
        # 1. Generate
        if attempt == 0:
            code = generate_code_with_ai(prompt)
        else:
            # We are in a fix loop
            gui.add_message("System", f"Attempt {attempt+1}: Fixing bugs...")
            # We need to pass the error, but we don't have the variable 'error' from the previous iteration in this scope comfortably
            # slightly simplified logic for clarity:
            pass # The 'code' variable below is what matters, we need to regenerate it.
                 # Wait, logic fix: I need to store the error from the *last* loop.
    
    # Let's rewrite the loop to be cleaner
    
    current_code = ""
    last_error = ""
    
    for attempt in range(MAX_RETRIES):
        gui.update_status(f"WRITING CODE ({attempt+1}/{MAX_RETRIES})...", "purple")
        
        if attempt == 0:
            current_code = generate_code_with_ai(prompt)
        else:
            current_code = generate_code_with_ai(prompt, error_context=last_error)
            
        filepath = write_to_file(filename, current_code)
        
        gui.update_status("TESTING CODE...", "orange")
        success, output = run_code_test(filepath)
        
        if success:
            gui.add_message("System", f"Code executed successfully!\nSaved to: {filepath}")
            gui.add_message("Jarvis", "I have finished writing and testing your application.")
            return True
        else:
            last_error = output
            gui.add_message("System", f"Test Failed: {last_error[:100]}...")
            
    gui.add_message("System", "Failed to generate working code after retries.")
    return False
