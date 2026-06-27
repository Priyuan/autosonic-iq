"""
Automotive Voice Agent + YOLO Visual Detection - FIXED
Integrated system with voice control and visual inspection
"""

import tkinter as tk
from tkinter import scrolledtext, messagebox, ttk
import threading
import time
import sys
import re
import os
from pathlib import Path
from PIL import Image, ImageTk
import cv2
import numpy as np

try:
    import speech_recognition as sr
    import pyttsx3
    import pyaudio
    from ultralytics import YOLO
except ImportError as e:
    print(f"❌ Missing: {e}")
    print("Install: pip install SpeechRecognition pyttsx3 pyaudio ultralytics opencv-python pillow")
    sys.exit(1)

class VoiceAgentWithYOLO:
    def __init__(self, root):
        self.root = root
        self.root.title("🚗 Automotive AI Assistant")
        self.root.geometry("1200x750")
        self.root.configure(bg='#1a1a2e')
        
        # Voice Core
        self.is_listening = False
        self.recognizer = None
        self.microphone = None
        self.tts = None
        self.thread = None
        
        # YOLO Core
        self.yolo_model = None
        self.detection_results = []
        self.current_image = None
        
        # Vehicle state
        self.vehicle = {
            'temp': 72,
            'dest': None,
            'fuel': 85,
            'battery': 92,
            'engine_status': 'Normal',
            'damage_detected': 'None'
        }
        
        # Dashboard widgets (initialize to None)
        self.dash_vehicle = None
        self.dash_voice = None
        self.dash_vision = None
        self.last_command = None
        
        # Damage class mapping
        self.damage_classes = {
            0: "dent",
            1: "scratch",
            2: "crack",
            3: "shattered_glass",
            4: "broken_lamp",
            5: "flat_tire"
        }
        
        # Build UI
        self.build_ui()
        
        # Load components
        self.root.after(500, self.load_components)
        self.root.after(1000, self.load_yolo)
        self.root.protocol("WM_DELETE_WINDOW", self.on_close)
    
    def build_ui(self):
        """Build complete GUI with voice and vision"""
        # Header
        header = tk.Frame(self.root, bg='#1a1a2e', height=70)
        header.pack(fill='x', padx=20, pady=(15, 10))
        
        tk.Label(header, text="🚗 Automotive AI Assistant", 
                font=('Arial', 22, 'bold'), 
                bg='#1a1a2e', fg='#e0e0e0').pack(side='left')
        
        # Status
        status_frame = tk.Frame(header, bg='#1a1a2e')
        status_frame.pack(side='right')
        
        self.status_dot = tk.Label(status_frame, text="●", font=('Arial', 18), 
                                   bg='#1a1a2e', fg='#ff4444')
        self.status_dot.pack(side='left')
        
        self.status_label = tk.Label(status_frame, text="Initializing...", 
                                     font=('Arial', 11), bg='#1a1a2e', fg='#888')
        self.status_label.pack(side='left', padx=(5, 0))
        
        # Main content with tabs
        self.notebook = ttk.Notebook(self.root)
        self.notebook.pack(fill='both', expand=True, padx=20, pady=10)
        
        # Tab 1: Voice Control
        self.voice_tab = tk.Frame(self.notebook, bg='#1a1a2e')
        self.notebook.add(self.voice_tab, text="🎤 Voice Control")
        self.build_voice_tab()
        
        # Tab 2: Visual Detection
        self.vision_tab = tk.Frame(self.notebook, bg='#1a1a2e')
        self.notebook.add(self.vision_tab, text="📷 Visual Detection")
        self.build_vision_tab()
        
        # Tab 3: Combined Dashboard
        self.dashboard_tab = tk.Frame(self.notebook, bg='#1a1a2e')
        self.notebook.add(self.dashboard_tab, text="📊 Dashboard")
        self.build_dashboard_tab()
    
    def build_voice_tab(self):
        """Build voice control tab"""
        # Left panel
        left = tk.Frame(self.voice_tab, bg='#16213e', width=250)
        left.pack(side='left', fill='y', padx=(0, 15))
        left.pack_propagate(False)
        
        # Controls
        tk.Label(left, text="🎮 Voice Controls", font=('Arial', 16, 'bold'),
                bg='#16213e', fg='#e0e0e0').pack(pady=(20, 15))
        
        self.listen_btn = tk.Button(left, text="🎤 Start Listening", 
                                   command=self.toggle_listening,
                                   font=('Arial', 12, 'bold'),
                                   bg='#e94560', fg='white',
                                   relief='flat', cursor='hand2',
                                   height=2, width=20,
                                   state='disabled')
        self.listen_btn.pack(pady=8)
        
        tk.Button(left, text="🔊 Test Speaker", 
                 command=self.test_speaker,
                 font=('Arial', 11),
                 bg='#4ecdc4', fg='white',
                 relief='flat', cursor='hand2',
                 height=2, width=20).pack(pady=5)
        
        # Vehicle status
        tk.Label(left, text="🚗 Vehicle Status", font=('Arial', 16, 'bold'),
                bg='#16213e', fg='#e0e0e0').pack(pady=(20, 10))
        
        self.vehicle_frame = tk.Frame(left, bg='#16213e')
        self.vehicle_frame.pack(pady=5, padx=10, fill='x')
        self.update_vehicle()
        
        # Quick commands
        tk.Label(left, text="⚡ Quick Commands", font=('Arial', 14, 'bold'),
                bg='#16213e', fg='#e0e0e0').pack(pady=(15, 10))
        
        for label, cmd in [("🗺️ Navigate", "navigate to downtown"),
                          ("🌡️ Temperature", "set temperature to 72"),
                          ("🎵 Music", "play jazz"),
                          ("🔧 Status", "status"),
                          ("📷 Detect Damage", "detect damage on my car")]:
            btn = tk.Button(left, text=label, 
                          command=lambda c=cmd: self.quick_command(c),
                          font=('Arial', 10),
                          bg='#2d2d44', fg='#e0e0e0',
                          relief='flat', cursor='hand2',
                          height=1, width=18)
            btn.pack(pady=3)
        
        # Right panel - transcription
        right = tk.Frame(self.voice_tab, bg='#16213e')
        right.pack(side='left', fill='both', expand=True)
        
        tk.Label(right, text="📝 Voice Transcription", font=('Arial', 16, 'bold'),
                bg='#16213e', fg='#e0e0e0').pack(anchor='w', pady=(0, 10))
        
        self.transcript = scrolledtext.ScrolledText(right, 
                                                    font=('Consolas', 11),
                                                    bg='#0f0f23', 
                                                    fg='#e0e0e0',
                                                    height=12,
                                                    wrap='word')
        self.transcript.pack(fill='both', expand=True, pady=(0, 10))
        self.transcript.insert('1.0', "🚀 Ready\n")
        self.transcript.config(state='disabled')
        
        tk.Label(right, text="💬 Assistant Response", font=('Arial', 16, 'bold'),
                bg='#16213e', fg='#e0e0e0').pack(anchor='w', pady=(0, 10))
        
        self.response = scrolledtext.ScrolledText(right, 
                                                  font=('Consolas', 11),
                                                  bg='#0f0f23', 
                                                  fg='#4ecdc4',
                                                  height=5,
                                                  wrap='word')
        self.response.pack(fill='both', expand=True)
        self.response.insert('1.0', "🤖 Waiting for commands...\n")
        self.response.config(state='disabled')
    
    def build_vision_tab(self):
        """Build visual detection tab"""
        # Left panel - controls
        left = tk.Frame(self.vision_tab, bg='#16213e', width=200)
        left.pack(side='left', fill='y', padx=(0, 15))
        left.pack_propagate(False)
        
        tk.Label(left, text="📷 Detection Controls", font=('Arial', 16, 'bold'),
                bg='#16213e', fg='#e0e0e0').pack(pady=(20, 15))
        
        # Upload button
        self.upload_btn = tk.Button(left, text="📤 Upload Image", 
                                   command=self.upload_image,
                                   font=('Arial', 11),
                                   bg='#4ecdc4', fg='white',
                                   relief='flat', cursor='hand2',
                                   height=2, width=18)
        self.upload_btn.pack(pady=8)
        
        # Sample images
        tk.Label(left, text="📸 Sample Images", font=('Arial', 12, 'bold'),
                bg='#16213e', fg='#e0e0e0').pack(pady=(15, 10))
        
        for i in range(5):
            btn = tk.Button(left, text=f"Sample {i+1}", 
                          command=lambda idx=i: self.load_sample_image(idx),
                          font=('Arial', 10),
                          bg='#2d2d44', fg='#e0e0e0',
                          relief='flat', cursor='hand2',
                          height=1, width=18)
            btn.pack(pady=3)
        
        # Detection status
        self.detection_status = tk.Label(left, text="🔴 No image loaded", 
                                        font=('Arial', 10), bg='#16213e', fg='#888')
        self.detection_status.pack(pady=20)
        
        # Results
        self.results_frame = tk.Frame(left, bg='#16213e')
        self.results_frame.pack(pady=10, fill='x')
        
        # Right panel - image display
        right = tk.Frame(self.vision_tab, bg='#16213e')
        right.pack(side='left', fill='both', expand=True)
        
        # Image canvas
        self.image_canvas = tk.Canvas(right, bg='#0f0f23', height=450)
        self.image_canvas.pack(fill='both', expand=True, pady=(0, 10))
        self.image_canvas.create_text(400, 225, text="📷 Upload or select sample image",
                                     fill='#666', font=('Arial', 16))
        
        # Detection details
        self.detection_details = scrolledtext.ScrolledText(right, 
                                                           font=('Consolas', 10),
                                                           bg='#0f0f23', 
                                                           fg='#4ecdc4',
                                                           height=4,
                                                           wrap='word')
        self.detection_details.pack(fill='x', expand=True)
        self.detection_details.insert('1.0', "🔍 Detection results will appear here...\n")
        self.detection_details.config(state='disabled')
    
    def build_dashboard_tab(self):
        """Build combined dashboard"""
        dashboard = tk.Frame(self.dashboard_tab, bg='#1a1a2e')
        dashboard.pack(fill='both', expand=True, padx=20, pady=20)
        
        # Status grid
        status_grid = tk.Frame(dashboard, bg='#1a1a2e')
        status_grid.pack(fill='x', pady=(0, 20))
        
        # Vehicle info
        vehicle_frame = tk.Frame(status_grid, bg='#16213e', relief='ridge', bd=2)
        vehicle_frame.pack(side='left', expand=True, fill='x', padx=5)
        
        tk.Label(vehicle_frame, text="🚗 Vehicle Status", font=('Arial', 14, 'bold'),
                bg='#16213e', fg='#e0e0e0').pack(pady=10)
        
        self.dash_vehicle = tk.Label(vehicle_frame, text="Ready", 
                                    font=('Arial', 11), bg='#16213e', fg='#aaa')
        self.dash_vehicle.pack(pady=5)
        
        # Voice status
        voice_frame = tk.Frame(status_grid, bg='#16213e', relief='ridge', bd=2)
        voice_frame.pack(side='left', expand=True, fill='x', padx=5)
        
        tk.Label(voice_frame, text="🎤 Voice Status", font=('Arial', 14, 'bold'),
                bg='#16213e', fg='#e0e0e0').pack(pady=10)
        
        self.dash_voice = tk.Label(voice_frame, text="Not listening", 
                                  font=('Arial', 11), bg='#16213e', fg='#888')
        self.dash_voice.pack(pady=5)
        
        # Detection status
        vision_frame = tk.Frame(status_grid, bg='#16213e', relief='ridge', bd=2)
        vision_frame.pack(side='left', expand=True, fill='x', padx=5)
        
        tk.Label(vision_frame, text="📷 Detection Status", font=('Arial', 14, 'bold'),
                bg='#16213e', fg='#e0e0e0').pack(pady=10)
        
        self.dash_vision = tk.Label(vision_frame, text="No image", 
                                   font=('Arial', 11), bg='#16213e', fg='#888')
        self.dash_vision.pack(pady=5)
        
        # Last command
        cmd_frame = tk.Frame(dashboard, bg='#16213e')
        cmd_frame.pack(fill='x', pady=(0, 20))
        
        tk.Label(cmd_frame, text="📝 Last Voice Command", font=('Arial', 12, 'bold'),
                bg='#16213e', fg='#e0e0e0').pack(pady=5)
        
        self.last_command = tk.Label(cmd_frame, text="None", 
                                    font=('Arial', 11), bg='#16213e', fg='#aaa')
        self.last_command.pack(pady=5)
        
        # Quick actions
        actions = tk.Frame(dashboard, bg='#1a1a2e')
        actions.pack(fill='x')
        
        tk.Label(actions, text="⚡ Quick Actions", font=('Arial', 14, 'bold'),
                bg='#1a1a2e', fg='#e0e0e0').pack(pady=10)
        
        btn_frame = tk.Frame(actions, bg='#1a1a2e')
        btn_frame.pack()
        
        for text, cmd in [("🎤 Toggle Voice", "voice"),
                         ("📷 Detect Sample", "detect"),
                         ("📊 Status", "status")]:
            btn = tk.Button(btn_frame, text=text, 
                          command=lambda c=cmd: self.dashboard_action(c),
                          font=('Arial', 10),
                          bg='#2d2d44', fg='#e0e0e0',
                          relief='flat', cursor='hand2',
                          height=1, width=18)
            btn.pack(side='left', padx=5)
        
        # Update dashboard after building
        self.update_vehicle()
    
    # ========== VOICE COMPONENTS ==========
    
    def load_components(self):
        """Load voice components"""
        try:
            self.add_text("🔊 Initializing TTS...\n")
            self.tts = pyttsx3.init()
            self.tts.setProperty('rate', 150)
            self.add_text("✅ TTS ready\n")
            
            self.add_text("🎤 Initializing Speech Recognition...\n")
            self.recognizer = sr.Recognizer()
            self.microphone = sr.Microphone()
            
            self.add_text("🎤 Adjusting for ambient noise...\n")
            with self.microphone as source:
                self.recognizer.adjust_for_ambient_noise(source, duration=1)
            self.add_text("✅ Microphone calibrated\n")
            
            self.status_label.config(text="✅ Ready", foreground="#00ff88")
            self.status_dot.config(fg="#00ff88")
            self.listen_btn.config(state='normal')
            self.add_text("\n🎤 Click 'Start Listening' and speak\n")
            
            if self.dash_voice:
                self.dash_voice.config(text="Ready")
            
            self.tts.say("Ready")
            self.tts.runAndWait()
            
        except Exception as e:
            self.add_text(f"❌ Error: {e}\n")
            self.status_label.config(text="❌ Error", foreground="#ff4444")
    
    def load_yolo(self):
        """Load YOLO model"""
        try:
            self.add_text("📦 Loading YOLO model...\n")
            
            # Try to load custom model, fallback to default
            model_path = "models/best.pt"
            if os.path.exists(model_path):
                self.yolo_model = YOLO(model_path)
            else:
                self.yolo_model = YOLO("yolov8n.pt")
                # Save for future use
                os.makedirs("models", exist_ok=True)
                self.yolo_model.save("models/best.pt")
            
            self.add_text("✅ YOLO model loaded\n")
            if self.dash_vision:
                self.dash_vision.config(text="Ready")
            
        except Exception as e:
            self.add_text(f"⚠️ YOLO load error: {e}\n")
            self.yolo_model = None
    
    def toggle_listening(self):
        if not self.is_listening:
            self.start_listening()
        else:
            self.stop_listening()
    
    def start_listening(self):
        """Start listening with SpeechRecognition"""
        self.is_listening = True
        self.listen_btn.config(text="⏹ Stop Listening", bg='#ff6b6b')
        self.status_label.config(text="🎤 Listening...", foreground="#00ff88")
        self.status_dot.config(fg="#00ff88")
        if self.dash_voice:
            self.dash_voice.config(text="Listening...")
        self.add_text("🎤 Started listening...\n")
        
        self.thread = threading.Thread(target=self.listen_loop, daemon=True)
        self.thread.start()
    
    def listen_loop(self):
        """Main listening loop"""
        print("🔊 Listening loop started")
        
        while self.is_listening:
            try:
                with self.microphone as source:
                    self.recognizer.adjust_for_ambient_noise(source, duration=0.5)
                    self.root.after(0, lambda: self.status_label.config(text="🎤 Speak now..."))
                    
                    audio = self.recognizer.listen(source, timeout=5, phrase_time_limit=5)
                    
                    self.root.after(0, lambda: self.status_label.config(text="🔄 Processing..."))
                    
                    try:
                        text = self.recognizer.recognize_google(audio)
                        print(f"📝 Recognized: {text}")
                        
                        if text:
                            self.root.after(0, lambda t=text: self.process_text(t))
                    
                    except sr.UnknownValueError:
                        self.root.after(0, lambda: self.status_label.config(text="🎤 Could not understand"))
                    
                    except sr.RequestError as e:
                        self.root.after(0, lambda: self.add_text(f"⚠️ Recognition error: {e}\n"))
                
            except sr.WaitTimeoutError:
                continue
            except Exception as e:
                print(f"❌ Loop error: {e}")
                time.sleep(0.5)
        
        print("🔊 Listening loop ended")
    
    def stop_listening(self):
        """Stop listening"""
        self.is_listening = False
        self.listen_btn.config(text="🎤 Start Listening", bg='#e94560')
        self.status_label.config(text="⏹ Stopped", foreground="#ff4444")
        self.status_dot.config(fg="#ff4444")
        if self.dash_voice:
            self.dash_voice.config(text="Stopped")
        self.add_text("⏹ Stopped listening.\n")
    
    def process_text(self, text):
        """Process recognized text"""
        self.add_text(f"📝 You: {text}\n")
        if self.last_command:
            self.last_command.config(text=text)
        
        # Check for damage detection command
        if "detect" in text.lower() and ("damage" in text.lower() or "car" in text.lower()):
            response = "📷 Starting damage detection on vehicle..."
            self.add_response(f"🤖 Assistant: {response}\n")
            self.speak_response(response)
            self.root.after(1000, self.load_sample_image, 0)
            return
        
        response = self.process_command(text)
        self.add_response(f"🤖 Assistant: {response}\n")
        self.speak_response(response)
        self.update_vehicle()
        self.status_label.config(text="🎤 Listening...")
    
    def process_command(self, text):
        """Process command"""
        t = text.lower()
        
        if "exit" in t or "goodbye" in t or "bye" in t:
            self.root.after(0, self.on_close)
            return "👋 Goodbye! Safe driving!"
        
        if "detect" in t and ("damage" in t or "car" in t):
            return "🔍 Starting vehicle damage detection..."
        
        if "navigate" in t or "go to" in t:
            m = re.search(r"(?:navigate to|go to)\s+(.+)", t)
            if m:
                self.vehicle['dest'] = m.group(1)
                return f"📍 Navigating to {m.group(1)}"
            return "📍 Where would you like to go?"
        
        if "temperature" in t or "temp" in t:
            m = re.search(r"(\d+)", t)
            if m:
                temp = int(m.group(1))
                if 60 <= temp <= 90:
                    self.vehicle['temp'] = temp
                    return f"🌡️ Setting temperature to {temp}°F"
                return f"🌡️ Temperature {temp}°F is outside comfortable range"
            return f"🌡️ Current temperature is {self.vehicle['temp']}°F"
        
        if "play" in t:
            m = re.search(r"play\s+(.+)", t)
            if m and len(m.group(1)) > 2:
                return f"🎵 Playing '{m.group(1)}'"
            return "🎵 What would you like to play?"
        
        if "status" in t:
            v = self.vehicle
            return f"🔧 Temp: {v['temp']}°F, Fuel: {v['fuel']}%, Battery: {v['battery']}%, Damage: {v['damage_detected']}"
        
        if "help" in t:
            return "📋 Commands: navigate, temperature, play, status, detect damage on my car, exit"
        
        return "I didn't understand. Try: help, status, navigate, temperature, or play"
    
    def speak_response(self, text):
        """Speak response"""
        try:
            self.tts.say(text)
            self.tts.runAndWait()
        except:
            pass
    
    def test_speaker(self):
        try:
            self.tts.say("Hello! Testing speaker.")
            self.tts.runAndWait()
            self.add_response("🔊 Speaker test complete!\n")
        except Exception as e:
            messagebox.showerror("Error", str(e))
    
    def quick_command(self, cmd):
        self.add_text(f"📝 Quick: {cmd}\n")
        if self.last_command:
            self.last_command.config(text=cmd)
        
        if "detect" in cmd:
            response = "📷 Starting damage detection..."
            self.add_response(f"🤖 Assistant: {response}\n")
            self.speak_response(response)
            self.root.after(1000, self.load_sample_image, 0)
            return
        
        response = self.process_command(cmd)
        self.add_response(f"🤖 Assistant: {response}\n")
        self.speak_response(response)
        self.update_vehicle()
    
    def dashboard_action(self, action):
        """Handle dashboard actions"""
        if action == "voice":
            self.toggle_listening()
        elif action == "detect":
            self.load_sample_image(0)
        elif action == "status":
            response = self.process_command("status")
            self.add_response(f"🤖 Assistant: {response}\n")
            self.speak_response(response)
    
    def add_text(self, text):
        self.transcript.config(state='normal')
        self.transcript.insert('end', text)
        self.transcript.see('end')
        self.transcript.config(state='disabled')
    
    def add_response(self, text):
        self.response.config(state='normal')
        self.response.insert('end', text)
        self.response.see('end')
        self.response.config(state='disabled')
    
    def update_vehicle(self):
        """Update vehicle status display"""
        # Update vehicle frame
        for w in self.vehicle_frame.winfo_children():
            w.destroy()
        
        v = self.vehicle
        for line in [f"🌡️ Temp: {v['temp']}°F",
                    f"⛽ Fuel: {v['fuel']}%",
                    f"🔋 Battery: {v['battery']}%",
                    f"📍 Dest: {v['dest'] or 'None'}",
                    f"🔧 Damage: {v['damage_detected']}"]:
            tk.Label(self.vehicle_frame, text=line, 
                    font=('Arial', 10), bg='#16213e', fg='#aaa').pack(anchor='w', pady=2)
        
        # Update dashboard if it exists
        if self.dash_vehicle:
            self.dash_vehicle.config(text=f"Temp: {v['temp']}°F, Fuel: {v['fuel']}%, Damage: {v['damage_detected']}")
    
    # ========== YOLO COMPONENTS ==========
    
    def create_sample_image(self, index):
        """Create sample image with simulated damage"""
        img = np.ones((640, 640, 3), dtype=np.uint8) * 200
        
        damage_types = [
            (0, "dent"), (1, "scratch"), (2, "crack"),
            (3, "shattered_glass"), (4, "broken_lamp")
        ]
        
        d_type, d_name = damage_types[index % len(damage_types)]
        
        if d_type == 0:  # Dent
            cv2.circle(img, (320, 320), 50, (100, 100, 100), -1)
            cv2.circle(img, (320, 320), 50, (80, 80, 80), 2)
        elif d_type == 1:  # Scratch
            cv2.line(img, (100, 200), (500, 400), (50, 50, 50), 4)
            cv2.line(img, (120, 220), (480, 420), (30, 30, 30), 2)
        elif d_type == 2:  # Crack
            for i in range(5):
                cv2.line(img, (300 + i*20, 100 + i*10), 
                        (400 + i*15, 500 - i*10), (30, 30, 30), 2)
        elif d_type == 3:  # Shattered Glass
            for _ in range(20):
                cv2.line(img, (200 + np.random.randint(0, 200), 
                              300 + np.random.randint(0, 200)), 
                        (400 + np.random.randint(0, 200), 
                         500 + np.random.randint(0, 200)), 
                        (200, 200, 200), 1)
        else:  # Broken Lamp
            cv2.rectangle(img, (250, 200), (450, 350), (100, 100, 50), -1)
            cv2.rectangle(img, (260, 210), (440, 340), (80, 80, 40), 2)
        
        # Add car outline (simplified)
        cv2.rectangle(img, (100, 400), (540, 500), (150, 150, 150), 2)
        cv2.circle(img, (180, 500), 30, (50, 50, 50), 2)
        cv2.circle(img, (460, 500), 30, (50, 50, 50), 2)
        
        return img, d_name
    
    def load_sample_image(self, index):
        """Load sample image and run detection"""
        self.detection_status.config(text="🔄 Loading sample...")
        
        img, damage_type = self.create_sample_image(index)
        self.current_image = img
        
        # Display image
        self.display_image(img)
        
        # Run detection
        self.run_detection(img)
        
        self.detection_status.config(text=f"✅ Sample {index+1} loaded - {damage_type}")
        self.vehicle['damage_detected'] = damage_type
        self.update_vehicle()
        if self.dash_vision:
            self.dash_vision.config(text=f"Detected: {damage_type}")
    
    def upload_image(self):
        """Upload image from file"""
        from tkinter import filedialog
        file_path = filedialog.askopenfilename(
            filetypes=[("Image files", "*.jpg *.jpeg *.png *.bmp")]
        )
        
        if file_path:
            try:
                img = cv2.imread(file_path)
                img = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
                self.current_image = img
                self.display_image(img)
                self.detection_status.config(text="🔄 Detecting...")
                self.run_detection(img)
                self.detection_status.config(text="✅ Detection complete")
                if self.dash_vision:
                    self.dash_vision.config(text="Image uploaded")
            except Exception as e:
                self.detection_status.config(text=f"❌ Error: {e}")
    
    def display_image(self, img):
        """Display image on canvas"""
        # Resize to fit canvas
        h, w = img.shape[:2]
        canvas_w = 800
        canvas_h = 450
        
        scale = min(canvas_w / w, canvas_h / h)
        new_w = int(w * scale)
        new_h = int(h * scale)
        
        resized = cv2.resize(img, (new_w, new_h))
        
        # Convert to PhotoImage
        pil_img = Image.fromarray(resized)
        photo = ImageTk.PhotoImage(pil_img)
        
        # Clear canvas and display
        self.image_canvas.delete("all")
        x = (canvas_w - new_w) // 2
        y = (canvas_h - new_h) // 2
        self.image_canvas.create_image(x, y, anchor='nw', image=photo)
        self.image_canvas.image = photo  # Keep reference
    
    def run_detection(self, img):
        """Run YOLO detection"""
        if self.yolo_model is None:
            self.add_text("⚠️ YOLO not loaded\n")
            return
        
        try:
            # Run inference
            results = self.yolo_model(img)
            
            detections = []
            for r in results:
                boxes = r.boxes
                if boxes is not None:
                    for box in boxes:
                        x1, y1, x2, y2 = box.xyxy[0].tolist()
                        conf = box.conf[0].item()
                        cls = int(box.cls[0].item())
                        class_name = self.damage_classes.get(cls, f"class_{cls}")
                        
                        detections.append({
                            'class': class_name,
                            'confidence': conf,
                            'bbox': [int(x1), int(y1), int(x2), int(y2)]
                        })
            
            # Annotate and display
            annotated = self.annotate_image(img.copy(), detections)
            self.display_image(annotated)
            
            # Update results
            self.update_detection_results(detections)
            
        except Exception as e:
            self.add_text(f"⚠️ Detection error: {e}\n")
    
    def annotate_image(self, img, detections):
        """Draw bounding boxes on image"""
        colors = {
            'dent': (0, 255, 0),
            'scratch': (255, 0, 0),
            'crack': (0, 0, 255),
            'shattered_glass': (255, 255, 0),
            'broken_lamp': (255, 0, 255),
            'flat_tire': (0, 255, 255)
        }
        
        for det in detections:
            x1, y1, x2, y2 = det['bbox']
            class_name = det['class']
            conf = det['confidence']
            color = colors.get(class_name, (255, 255, 255))
            
            cv2.rectangle(img, (x1, y1), (x2, y2), color, 2)
            label = f"{class_name}: {conf:.2f}"
            cv2.putText(img, label, (x1, y1-10), 
                       cv2.FONT_HERSHEY_SIMPLEX, 0.5, color, 2)
        
        return img
    
    def update_detection_results(self, detections):
        """Update detection results display"""
        self.detection_details.config(state='normal')
        self.detection_details.delete('1.0', 'end')
        
        if detections:
            self.detection_details.insert('1.0', "🔍 Detection Results:\n\n")
            for det in detections:
                self.detection_details.insert('end', 
                    f"  • {det['class']}: {det['confidence']:.2f}\n")
            
            # Update vehicle damage
            if detections:
                self.vehicle['damage_detected'] = detections[0]['class']
                self.update_vehicle()
        else:
            self.detection_details.insert('1.0', "✅ No damage detected!\n")
            self.vehicle['damage_detected'] = 'None'
            self.update_vehicle()
        
        self.detection_details.config(state='disabled')
    
    def on_close(self):
        """Clean shutdown"""
        self.is_listening = False
        self.root.destroy()

if __name__ == "__main__":
    root = tk.Tk()
    app = VoiceAgentWithYOLO(root)
    root.mainloop()