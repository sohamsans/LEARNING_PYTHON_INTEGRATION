import customtkinter as ctk
import threading

# --- CONFIGURATION ---
ctk.set_appearance_mode("Dark")
ctk.set_default_color_theme("blue")

class JarvisGUI(ctk.CTk):
    def __init__(self, start_callback, input_queue, stop_callback):
        super().__init__()
        
        self.input_queue = input_queue
        self.stop_callback = stop_callback
        self.start_jarvis = start_callback
        self.running = False

        # Window Setup
        self.title("JARVIS AI")
        self.geometry("500x700") # Increased height for input area
        self.resizable(False, False)

        # 1. STATUS INDICATOR (The "Arc Reactor")
        self.status_label = ctk.CTkLabel(
            self, 
            text="OFFLINE", 
            font=("Roboto Medium", 20),
            text_color="#555555"
        )
        self.status_label.pack(pady=(20, 5))

        # Visual Circle
        self.status_ring = ctk.CTkProgressBar(
            self, 
            width=200, 
            height=20, 
            corner_radius=10, 
            mode="indeterminate"
        )
        self.status_ring.pack(pady=5)
        self.status_ring.set(0)

        # 2. CHAT AREA
        self.chat_box = ctk.CTkTextbox(
            self, 
            width=460, 
            height=350, 
            corner_radius=15,
            font=("Consolas", 14),
            state="disabled"
        )
        self.chat_box.pack(pady=15)

        # 3. INPUT AREA (New)
        self.input_frame = ctk.CTkFrame(self, fg_color="transparent")
        self.input_frame.pack(pady=5, padx=20, fill="x")

        self.entry = ctk.CTkEntry(
            self.input_frame, 
            placeholder_text="Type a command...",
            font=("Roboto", 14),
            height=40
        )
        self.entry.pack(side="left", fill="x", expand=True, padx=(0, 10))
        self.entry.bind("<Return>", self.send_text)

        self.send_btn = ctk.CTkButton(
            self.input_frame, 
            text="SEND", 
            command=self.send_text,
            width=80,
            height=40
        )
        self.send_btn.pack(side="right")

        # 4. CONTROL BUTTONS
        self.controls_frame = ctk.CTkFrame(self, fg_color="transparent")
        self.controls_frame.pack(pady=20)

        self.start_btn = ctk.CTkButton(
            self.controls_frame, 
            text="INITIALIZE SYSTEM", 
            command=self.on_start,
            height=45,
            width=180,
            font=("Roboto Bold", 16),
            fg_color="#0066cc",
            hover_color="#0055aa"
        )
        self.start_btn.pack(side="left", padx=10)

        self.stop_btn = ctk.CTkButton(
            self.controls_frame, 
            text="STOP", 
            command=self.on_stop,
            height=45,
            width=100,
            font=("Roboto Bold", 16),
            fg_color="#cc3333",
            hover_color="#aa2222",
            state="disabled"
        )
        self.stop_btn.pack(side="left", padx=10)

    def on_start(self):
        if not self.running:
            self.running = True
            self.start_btn.configure(text="SYSTEM ACTIVE", state="disabled", fg_color="#228822")
            self.stop_btn.configure(state="normal")
            self.status_ring.start()
            threading.Thread(target=self.start_jarvis, daemon=True).start()

    def on_stop(self):
        """Interrupts audio/processing"""
        self.stop_callback()

    def send_text(self, event=None):
        text = self.entry.get().strip()
        if text:
            self.input_queue.put(("text", text))
            self.entry.delete(0, "end")

    def update_status(self, text, color="cyan"):
        self.status_label.configure(text=text, text_color=color)
        if color == "red":
            self.status_ring.configure(progress_color="#ff3333")
        elif color == "green":
            self.status_ring.configure(progress_color="#33ff33")
        else:
            self.status_ring.configure(progress_color="#33ccff")

    def add_message(self, sender, text):
        self.chat_box.configure(state="normal")
        if sender == "You":
            self.chat_box.insert("end", f"\n👤 You: {text}\n")
        else:
            self.chat_box.insert("end", f"\n🤖 Jarvis: {text}\n")
        self.chat_box.configure(state="disabled")
        self.chat_box.see("end")