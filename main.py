import tkinter as tk
from tkinter import ttk
import threading
import time
import base64
import io
from PIL import Image, ImageGrab
import google.generativeai as genai
from openai import OpenAI
import keyboard
from pynput import mouse
import pyperclip

# Configuration
GEMINI_API_KEY = "AIzaSyCP1ZBWceQM3JniZUfZykvQMeJYBdYWD50" # Copied from electron app
OPENAI_API_KEY = "" # Copied from electron app

# Initialize APIs
genai.configure(api_key=GEMINI_API_KEY)
client = OpenAI(api_key=OPENAI_API_KEY)

class OverlayApp:
    def __init__(self, root):
        self.root = root
        self.should_close = False
        
        # Window setup
        self.root.overrideredirect(True)  # Remove title bar
        self.root.attributes("-topmost", True)  # Always on top
        self.root.attributes("-transparentcolor", "black")  # Make black transparent
        self.root.config(bg="black")

        # Hide from screen capture/sharing (Windows only)
        try:
            import ctypes
            hwnd = ctypes.windll.user32.GetParent(self.root.winfo_id())
            if hwnd == 0:
                hwnd = self.root.winfo_id()
            # 0x00000011 = WDA_EXCLUDEFROMCAPTURE
            ctypes.windll.user32.SetWindowDisplayAffinity(hwnd, 0x00000011)
        except Exception as e:
            print(f"Failed to set window affinity: {e}")
        
        # Screen dimensions
        self.screen_width = self.root.winfo_screenwidth()
        self.screen_height = self.root.winfo_screenheight()
        
        # Initial position (bottom right)
        self.update_position()
        
        # Status Label (Watermark style)
        self.status_var = tk.StringVar(value="Activate Windows")
        
        self.label = tk.Label(
            root, 
            textvariable=self.status_var, 
            font=("Segoe UI", 16), 
            fg="white", 
            bg="black", 
            justify="left",
            anchor="e"
        )
        self.label.pack(padx=20, pady=20)
        
        # Make the label semi-transparent (simulated by text color opacity is hard in tk, 
        # but we can use a gray color to simulate transparency on black background if not using alpha channel per pixel)
        # Tkinter font transparency is tricky. We'll use a gray color to mimic the look.
        self.label.config(fg="#CCCCCC") 
        
        # Start listeners
        self.setup_listeners()

    def update_position(self):
        # Position bottom right
        window_width = 250
        window_height = 80
        x_pos = self.screen_width - window_width - 20
        y_pos = self.screen_height - window_height - 20
        self.root.geometry(f"{window_width}x{window_height}+{x_pos}+{y_pos}")

    def update_status(self, text, is_watermark=False):
        self.status_var.set(text)
        if is_watermark:
            self.label.config(fg="#CCCCCC", font=("Segoe UI", 16), justify="left")
        else:
            self.label.config(fg="#CCCCCC", font=("Segoe UI", 12), justify="center")
            
    def setup_listeners(self):
        # Keyboard listener for Paste (Ctrl+V), Gemini (Alt+V), and ChatGPT (Alt+C)
        keyboard.add_hotkey('ctrl+v', self.on_paste_hotkey)
        keyboard.add_hotkey('alt+v', lambda: self.trigger_capture("gemini"))
        keyboard.add_hotkey('alt+c', lambda: self.trigger_capture("chatgpt"))
        
        # Mouse listener for Middle Click
        self.mouse_listener = mouse.Listener(on_click=self.on_click)
        self.mouse_listener.start()

    def on_click(self, x, y, button, pressed):
        if pressed and button == mouse.Button.middle:
            self.trigger_capture()

    def on_paste_hotkey(self):
        # Check clipboard for image
        im = ImageGrab.grabclipboard()
        if isinstance(im, Image.Image):
            self.process_image(im)

    def trigger_capture(self, model="default"):
        self.update_status("Capturing...")
        # Small delay to let UI update
        self.root.after(100, lambda: self._capture_screen(model))

    def _capture_screen(self, model):
        try:
            # Capture full screen
            screenshot = ImageGrab.grab()
            self.process_image(screenshot, model)
        except Exception as e:
            print(f"Capture failed: {e}")
            self.update_status("Capture Failed")
            self.root.after(2000, self.reset_watermark)

    def process_image(self, image, model="default"):
        status_text = "Analyzing..."
        if model == "gemini": status_text = "Analyzing with Gemini..."
        if model == "chatgpt": status_text = "Analyzing with ChatGPT..."
        
        self.update_status(status_text)
        
        # Run analysis in separate thread to not block UI
        threading.Thread(target=self._analyze_thread, args=(image, model), daemon=True).start()

    def _analyze_thread(self, image, model_choice):
        try:
            # Convert to base64
            buffered = io.BytesIO()
            image.save(buffered, format="PNG")
            img_bytes = buffered.getvalue()
            
            # Helper for Gemini
            def call_gemini():
                model = genai.GenerativeModel('gemini-3-flash-preview')
                response = model.generate_content([
                    """
                    You are an expert exam solver. 
                    Return ONLY the correct option letter (A, B, C, or D) or a very short answer (max 3 words).
                    Output Format: Just the answer. No explanation.
                    """,
                    {'mime_type': 'image/png', 'data': img_bytes}
                ])
                return response.text.strip()

            # Helper for ChatGPT
            def call_chatgpt():
                base64_image = base64.b64encode(img_bytes).decode('utf-8')
                response = client.chat.completions.create(
                    model="gpt-4o",
                    messages=[
                        {
                            "role": "user",
                            "content": [
                                {
                                    "type": "text",
                                    "text": "You are an expert exam solver. Return ONLY the correct option letter or a very short answer. No explanation."
                                },
                                {
                                    "type": "image_url",
                                    "image_url": {
                                        "url": f"data:image/png;base64,{base64_image}"
                                    }
                                }
                            ]
                        }
                    ],
                    max_completion_tokens=1000
                )
                return response.choices[0].message.content.strip()

            if model_choice == "gemini":
                answer = call_gemini()
                self.show_answer(answer)
            elif model_choice == "chatgpt":
                answer = call_chatgpt()
                self.show_answer(answer)
            else:
                # Default flow (Gemini -> ChatGPT fallback)
                try:
                    answer = call_gemini()
                    self.show_answer(answer)
                except:
                    try:
                        self.update_status("Gemini Failed, Trying ChatGPT...")
                        answer = call_chatgpt()
                        self.show_answer(answer)
                    except:
                        raise Exception("Both models failed")

        except Exception as e:
            import traceback
            traceback.print_exc()
            print(f"General Processing error: {e}")
            self.update_status(f"AI Failed: {str(e)[:20]}")
            self.root.after(3000, self.reset_watermark)

    def show_answer(self, answer):
        self.update_status(answer)
        # Keep answer on screen for a bit needs user interaction to dismiss? 
        # The original app had an overlay. We'll just show it in the text for now or make it big.
        # Let's make it big and clear.
        self.label.config(font=("Segoe UI", 18, "bold"), fg="#CCCCCC") # Light gray for success
        
        # Reset after 5 seconds or allow click to dismiss
        self.root.after(5000, self.reset_watermark)

    def reset_watermark(self):
        self.update_status("Activate Windows", is_watermark=True)

if __name__ == "__main__":
    root = tk.Tk()
    app = OverlayApp(root)
    root.mainloop()
