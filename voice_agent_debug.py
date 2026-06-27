"""
Automotive Voice Agent - Debug Version
Shows exactly what's happening
"""

import tkinter as tk
from tkinter import scrolledtext, messagebox
import threading
import json
import time
import sys
import re
from pathlib import Path

try:
    import pyaudio
    import vosk
    import pyttsx3
except ImportError as e:
    print(f"❌ Missing: {e}")
    sys.exit(1)

class VoiceAgentDebug:
    def __init__(self, root):
        self.root = root
        self.root.title("🚗 Voice Agent - Debug")
        self.root.geometry("900x650")
        self.root.configure(bg='#1a1a2e')
        
        # Core
        self.is_listening = False
        self.model = None
        self.recognizer = None
        self.tts = None
        self.stream = None
        self.p = None
        self.device_index = None
        self.thread = None
        self.running = True  # For thread control
        
        # Vehicle state
        self.vehicle = {'temp': 72, 'dest': None, 'fuel': 85, 'battery': 92}
        
        # Build UI
        self.build_ui()
        
        # Load components
        self.root.after(500, self.load_components)
        self.root.protocol("WM_DELETE_WINDOW", self.on_close)
    
    def build_ui(self):
        """Build GUI"""
        # Header
        header = tk.Frame(self.root, bg='#1a1a2e', height=70)
        header.pack(fill='x', padx=20, pady=(15, 10))
        
        tk.Label(header, text="🚗 Automotive Voice Agent (Debug)", 
                font=('Arial', 20, 'bold'), 
                bg='#1a1a2e', fg='#e0e0e0').pack(side='left')
        
        status_frame = tk.Frame(header, bg='#1a1a2e')
        status_frame.pack(side='right')
        
        self.status_dot = tk.Label(status_frame, text="●", font=('Arial', 18), 
                                   bg='#1a1a2e', fg='#ff4444')
        self.status_dot.pack(side='left')
        
        self.status_label = tk.Label(status_frame, text="Initializing...", 
                                     font=('Arial', 11), bg='#1a1a2e', fg='#888')
        self.status_label.pack(side='left', padx=(5, 0))
        
        # Main
        main = tk.Frame(self.root, bg='#1a1a2e')
        main.pack(fill='both', expand=True, padx=20, pady=5)
        
        # Left panel
        left = tk.Frame(main, bg='#16213e', width=220)
        left.pack(side='left', fill='y', padx=(0, 15))
        left.pack_propagate(False)
        
        # Controls
        tk.Label(left, text="🎮 Controls", font=('Arial', 16, 'bold'),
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
        
        # Debug info
        tk.Label(left, text="🐛 Debug Info", font=('Arial', 14, 'bold'),
                bg='#16213e', fg='#e0e0e0').pack(pady=(20, 10))
        
        self.debug_label = tk.Label(left, text="Ready", 
                                   font=('Arial', 10), bg='#16213e', fg='#aaa')
        self.debug_label.pack(pady=5)
        
        # Vehicle
        tk.Label(left, text="🚗 Vehicle", font=('Arial', 14, 'bold'),
                bg='#16213e', fg='#e0e0e0').pack(pady=(15, 10))
        
        self.vehicle_frame = tk.Frame(left, bg='#16213e')
        self.vehicle_frame.pack(pady=5, padx=10, fill='x')
        self.update_vehicle()
        
        # Quick commands
        tk.Label(left, text="⚡ Quick", font=('Arial', 14, 'bold'),
                bg='#16213e', fg='#e0e0e0').pack(pady=(15, 10))
        
        for label, cmd in [("🗺️ Navigate", "navigate to downtown"),
                          ("🌡️ Temp", "set temperature to 72"),
                          ("🎵 Music", "play jazz"),
                          ("🔧 Status", "status")]:
            btn = tk.Button(left, text=label, 
                          command=lambda c=cmd: self.quick_command(c),
                          font=('Arial', 10),
                          bg='#2d2d44', fg='#e0e0e0',
                          relief='flat', cursor='hand2',
                          height=1, width=18)
            btn.pack(pady=3)
        
        # Right panel
        right = tk.Frame(main, bg='#16213e')
        right.pack(side='left', fill='both', expand=True)
        
        # Transcription
        tk.Label(right, text="📝 Transcription", font=('Arial', 16, 'bold'),
                bg='#16213e', fg='#e0e0e0').pack(anchor='w', pady=(0, 10))
        
        self.transcript = scrolledtext.ScrolledText(right, 
                                                    font=('Consolas', 11),
                                                    bg='#0f0f23', 
                                                    fg='#e0e0e0',
                                                    height=12,
                                                    wrap='word')
        self.transcript.pack(fill='both', expand=True, pady=(0, 10))
        self.transcript.insert('1.0', "🚀 Debug Mode\n")
        self.transcript.config(state='disabled')
        
        # Response
        tk.Label(right, text="💬 Response", font=('Arial', 16, 'bold'),
                bg='#16213e', fg='#e0e0e0').pack(anchor='w', pady=(0, 10))
        
        self.response = scrolledtext.ScrolledText(right, 
                                                  font=('Consolas', 11),
                                                  bg='#0f0f23', 
                                                  fg='#4ecdc4',
                                                  height=5,
                                                  wrap='word')
        self.response.pack(fill='both', expand=True)
        self.response.insert('1.0', "🤖 Waiting...\n")
        self.response.config(state='disabled')
    
    def load_components(self):
        """Load all components"""
        try:
            self.add_text("📦 Loading model...\n")
            model_path = Path("data/models/vosk-model-small-en-us-0.15")
            if not model_path.exists():
                self.status_label.config(text="❌ Model missing", foreground="#ff4444")
                return
            
            self.model = vosk.Model(str(model_path))
            self.recognizer = vosk.KaldiRecognizer(self.model, 16000)
            self.add_text("✅ Model loaded\n")
            
            self.add_text("🔊 Initializing TTS...\n")
            self.tts = pyttsx3.init()
            self.tts.setProperty('rate', 150)
            self.add_text("✅ TTS ready\n")
            
            self.add_text("🎤 Finding microphone...\n")
            self.p = pyaudio.PyAudio()
            
            for i in range(self.p.get_device_count()):
                info = self.p.get_device_info_by_index(i)
                if info['maxInputChannels'] > 0:
                    try:
                        test = self.p.open(
                            format=pyaudio.paInt16,
                            channels=1,
                            rate=16000,
                            input=True,
                            input_device_index=i,
                            frames_per_buffer=4096
                        )
                        test.close()
                        self.device_index = i
                        self.add_text(f"✅ Mic: {info['name']}\n")
                        break
                    except Exception as e:
                        self.add_text(f"❌ Device {i} failed: {e}\n")
            
            if self.device_index is None:
                self.status_label.config(text="❌ No mic", foreground="#ff4444")
                self.add_text("❌ No microphone found!\n")
                return
            
            self.status_label.config(text="✅ Ready", foreground="#00ff88")
            self.status_dot.config(fg="#00ff88")
            self.listen_btn.config(state='normal')
            self.add_text("\n🎤 Click 'Start Listening'\n")
            self.debug_label.config(text="✅ Ready")
            
            self.tts.say("Ready")
            self.tts.runAndWait()
            
        except Exception as e:
            self.add_text(f"❌ Error: {e}\n")
            self.status_label.config(text="❌ Error", foreground="#ff4444")
    
    def update_vehicle(self):
        for w in self.vehicle_frame.winfo_children():
            w.destroy()
        
        v = self.vehicle
        for line in [f"🌡️ Temp: {v['temp']}°F",
                    f"⛽ Fuel: {v['fuel']}%",
                    f"🔋 Battery: {v['battery']}%",
                    f"📍 Dest: {v['dest'] or 'None'}"]:
            tk.Label(self.vehicle_frame, text=line, 
                    font=('Arial', 10), bg='#16213e', fg='#aaa').pack(anchor='w', pady=2)
    
    def toggle_listening(self):
        if not self.is_listening:
            self.start_listening()
        else:
            self.stop_listening()
    
    def start_listening(self):
        """Start listening with debug"""
        try:
            self.add_text("🎤 Opening stream...\n")
            self.debug_label.config(text="🎤 Opening...")
            
            self.stream = self.p.open(
                format=pyaudio.paInt16,
                channels=1,
                rate=16000,
                input=True,
                input_device_index=self.device_index,
                frames_per_buffer=4096
            )
            
            self.add_text("✅ Stream opened!\n")
            self.debug_label.config(text="✅ Stream open")
            
            self.is_listening = True
            self.listen_btn.config(text="⏹ Stop", bg='#ff6b6b')
            self.status_label.config(text="🎤 Listening...", foreground="#00ff88")
            self.status_dot.config(fg="#00ff88")
            self.add_text("🎤 Listening...\n")
            self.debug_label.config(text="🎤 Listening...")
            
            # Reset recognizer
            self.recognizer = vosk.KaldiRecognizer(self.model, 16000)
            
            # Start thread with proper error handling
            self.thread = threading.Thread(target=self.listen_loop, daemon=True)
            self.thread.start()
            
            # Monitor thread
            self.root.after(100, self.check_thread)
            
        except Exception as e:
            self.add_text(f"❌ Error: {e}\n")
            self.debug_label.config(text=f"❌ {e}")
            messagebox.showerror("Error", str(e))
    
    def listen_loop(self):
        """Main listening loop with debug"""
        self.add_text("🔊 Loop started\n")
        self.debug_label.config(text="🔊 Running")
        print("🔊 Listen loop STARTED")
        
        counter = 0
        while self.is_listening:
            try:
                # Read audio
                data = self.stream.read(4096, exception_on_overflow=False)
                counter += 1
                
                # Print every 100 iterations to show it's alive
                if counter % 100 == 0:
                    print(f"🔊 Loop alive: {counter} iterations")
                    self.root.after(0, lambda: self.debug_label.config(text=f"🔊 Running ({counter})"))
                
                # Process with Vosk
                if self.recognizer.AcceptWaveform(data):
                    result = json.loads(self.recognizer.Result())
                    text = result.get("text", "")
                    if text:
                        print(f"📝 Recognized: {text}")
                        self.root.after(0, lambda t=text: self.process_text(t))
                
            except Exception as e:
                print(f"❌ Loop error: {e}")
                self.root.after(0, lambda: self.debug_label.config(text=f"❌ {e}"))
                break
        
        print("🔊 Listen loop ENDED")
        self.root.after(0, lambda: self.debug_label.config(text="⏹ Ended"))
    
    def check_thread(self):
        """Monitor thread status"""
        if self.is_listening:
            if self.thread and not self.thread.is_alive():
                self.add_text("⚠️ Thread died!\n")
                self.debug_label.config(text="⚠️ Thread died")
                self.stop_listening()
            else:
                self.root.after(1000, self.check_thread)
    
    def stop_listening(self):
        """Stop listening"""
        self.add_text("⏹ Stopping...\n")
        self.debug_label.config(text="⏹ Stopping...")
        
        self.is_listening = False
        
        if self.stream:
            try:
                self.stream.stop_stream()
                self.stream.close()
            except Exception as e:
                self.add_text(f"⚠️ Close error: {e}\n")
            self.stream = None
        
        self.listen_btn.config(text="🎤 Start", bg='#e94560')
        self.status_label.config(text="⏹ Stopped", foreground="#ff4444")
        self.status_dot.config(fg="#ff4444")
        self.add_text("⏹ Stopped\n")
        self.debug_label.config(text="⏹ Stopped")
    
    def process_text(self, text):
        """Process recognized text"""
        self.add_text(f"📝 You: {text}\n")
        
        response = self.process_command(text)
        self.add_response(f"🤖 {response}\n")
        
        try:
            self.tts.say(response)
            self.tts.runAndWait()
        except:
            pass
        
        self.update_vehicle()
    
    def process_command(self, text):
        t = text.lower()
        
        if "exit" in t or "goodbye" in t:
            self.root.after(0, self.on_close)
            return "👋 Goodbye!"
        
        if "navigate" in t or "go to" in t:
            m = re.search(r"(?:navigate to|go to)\s+(.+)", t)
            if m:
                self.vehicle['dest'] = m.group(1)
                return f"📍 Navigating to {m.group(1)}"
            return "📍 Where to?"
        
        if "temperature" in t or "temp" in t:
            m = re.search(r"(\d+)", t)
            if m:
                temp = int(m.group(1))
                if 60 <= temp <= 90:
                    self.vehicle['temp'] = temp
                    return f"🌡️ Set to {temp}°F"
                return f"🌡️ {temp}°F invalid"
            return f"🌡️ Current: {self.vehicle['temp']}°F"
        
        if "play" in t:
            m = re.search(r"play\s+(.+)", t)
            if m and len(m.group(1)) > 2:
                return f"🎵 Playing {m.group(1)}"
            return "🎵 What to play?"
        
        if "status" in t:
            v = self.vehicle
            return f"🔧 Temp: {v['temp']}°F, Fuel: {v['fuel']}%, Batt: {v['battery']}%, Dest: {v['dest'] or 'None'}"
        
        if "help" in t:
            return "Commands: navigate, temperature, play, status, exit"
        
        return "Try: help, status, navigate, temperature, play"
    
    def test_speaker(self):
        try:
            self.tts.say("Testing speaker")
            self.tts.runAndWait()
            self.add_response("🔊 Test OK\n")
        except Exception as e:
            messagebox.showerror("Error", str(e))
    
    def quick_command(self, cmd):
        self.add_text(f"📝 Quick: {cmd}\n")
        response = self.process_command(cmd)
        self.add_response(f"🤖 {response}\n")
        try:
            self.tts.say(response)
            self.tts.runAndWait()
        except:
            pass
        self.update_vehicle()
    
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
    
    def on_close(self):
        self.is_listening = False
        if self.stream:
            try:
                self.stream.stop_stream()
                self.stream.close()
            except:
                pass
        if self.p:
            self.p.terminate()
        self.root.destroy()

if __name__ == "__main__":
    root = tk.Tk()
    app = VoiceAgentDebug(root)
    root.mainloop()