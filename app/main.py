"""
Automotive Voice Agent - Complete Working Application
Simplified, reliable, with proper transcription
"""

import tkinter as tk
from tkinter import scrolledtext, messagebox
import threading
import json
import time
import sys
import re
from pathlib import Path

# Add parent to path
sys.path.insert(0, str(Path(__file__).parent.parent))

# Import required packages
try:
    import pyaudio
    import vosk
    import pyttsx3
except ImportError as e:
    print(f"❌ Missing dependency: {e}")
    sys.exit(1)

class AutomotiveVoiceAgentApp:
    def __init__(self, root):
        self.root = root
        self.root.title("🚗 Automotive Voice Agent")
        self.root.geometry("950x700")
        self.root.configure(bg='#1a1a2e')
        self.root.resizable(True, True)
        
        # Core components
        self.is_listening = False
        self.recognizer = None
        self.model = None
        self.tts = None
        self.stream = None
        self.p = None
        self.listening_thread = None
        self.device_index = None
        
        # Vehicle state
        self.vehicle_state = {
            'temperature': 72,
            'destination': None,
            'fuel_level': 85,
            'battery': 92,
            'engine_status': 'Normal'
        }
        
        # Build GUI
        self.build_ui()
        
        # Load components
        self.root.after(500, self.load_components)
        self.root.protocol("WM_DELETE_WINDOW", self.on_close)
    
    def load_components(self):
        """Load all components"""
        try:
            # Load model
            model_path = Path("data/models/vosk-model-small-en-us-0.15")
            if not model_path.exists():
                self.update_status("❌ Model Not Found", "#ff4444")
                self.add_transcript("❌ Model not found!\n")
                return
            
            self.model = vosk.Model(str(model_path))
            self.recognizer = vosk.KaldiRecognizer(self.model, 16000)
            self.add_transcript("✅ Model loaded\n")
            
            # Initialize TTS
            self.tts = pyttsx3.init()
            self.tts.setProperty('rate', 150)
            self.add_transcript("✅ TTS ready\n")
            
            # Find microphone
            self.p = pyaudio.PyAudio()
            
            for i in range(self.p.get_device_count()):
                info = self.p.get_device_info_by_index(i)
                if info['maxInputChannels'] > 0:
                    try:
                        test_stream = self.p.open(
                            format=pyaudio.paInt16,
                            channels=1,
                            rate=16000,
                            input=True,
                            input_device_index=i,
                            frames_per_buffer=4096
                        )
                        test_stream.close()
                        self.device_index = i
                        self.add_transcript(f"✅ Microphone: {info['name']}\n")
                        break
                    except:
                        continue
            
            if self.device_index is None:
                self.update_status("❌ No Microphone", "#ff4444")
                self.add_transcript("❌ No microphone found!\n")
                return
            
            self.update_status("✅ Ready", "#00ff88")
            self.listen_btn.config(state='normal')
            self.add_transcript("\n🎤 Click 'Start Listening' and speak\n")
            
            # Test voice
            self.tts.say("Voice agent ready")
            self.tts.runAndWait()
                
        except Exception as e:
            self.add_transcript(f"❌ Error: {e}\n")
            self.update_status("❌ Error", "#ff4444")
    
    def update_status(self, text, color="#ffffff"):
        self.status_label.config(text=text, foreground=color)
        if color == "#00ff88":
            self.status_dot.config(fg="#00ff88")
        elif color == "#ff4444":
            self.status_dot.config(fg="#ff4444")
        else:
            self.status_dot.config(fg="#ffaa00")
        self.root.update()
    
    def build_ui(self):
        """Build GUI"""
        # Header
        header = tk.Frame(self.root, bg='#1a1a2e', height=80)
        header.pack(fill='x', padx=20, pady=(15, 10))
        
        title = tk.Label(header, text="🚗 Automotive Voice Agent", 
                        font=('Arial', 24, 'bold'), 
                        bg='#1a1a2e', fg='#e0e0e0')
        title.pack(side='left')
        
        status_frame = tk.Frame(header, bg='#1a1a2e')
        status_frame.pack(side='right')
        
        self.status_dot = tk.Label(status_frame, text="●", font=('Arial', 20), 
                                   bg='#1a1a2e', fg='#ff4444')
        self.status_dot.pack(side='left')
        
        self.status_label = tk.Label(status_frame, text="Initializing...", 
                                     font=('Arial', 12), bg='#1a1a2e', fg='#888')
        self.status_label.pack(side='left', padx=(8, 0))
        
        # Main content
        main = tk.Frame(self.root, bg='#1a1a2e')
        main.pack(fill='both', expand=True, padx=20, pady=5)
        
        # Left panel
        left_panel = tk.Frame(main, bg='#16213e', width=240)
        left_panel.pack(side='left', fill='y', padx=(0, 15))
        left_panel.pack_propagate(False)
        
        # Controls
        tk.Label(left_panel, text="🎮 Controls", font=('Arial', 16, 'bold'),
                bg='#16213e', fg='#e0e0e0').pack(pady=(20, 15))
        
        self.listen_btn = tk.Button(left_panel, text="🎤 Start Listening", 
                                   command=self.toggle_listening,
                                   font=('Arial', 12, 'bold'),
                                   bg='#e94560', fg='white', 
                                   relief='flat', cursor='hand2',
                                   height=2, width=22,
                                   state='disabled')
        self.listen_btn.pack(pady=8)
        
        self.speak_btn = tk.Button(left_panel, text="🔊 Test Speaker", 
                                  command=self.test_speaker,
                                  font=('Arial', 11),
                                  bg='#4ecdc4', fg='white',
                                  relief='flat', cursor='hand2',
                                  height=2, width=22)
        self.speak_btn.pack(pady=5)
        
        # Vehicle status
        tk.Label(left_panel, text="🚗 Vehicle Status", font=('Arial', 16, 'bold'),
                bg='#16213e', fg='#e0e0e0').pack(pady=(20, 10))
        
        self.vehicle_frame = tk.Frame(left_panel, bg='#16213e')
        self.vehicle_frame.pack(pady=5, padx=10, fill='x')
        self.update_vehicle_display()
        
        # Quick commands
        tk.Label(left_panel, text="⚡ Quick Commands", font=('Arial', 14, 'bold'),
                bg='#16213e', fg='#e0e0e0').pack(pady=(15, 10))
        
        quick_commands = [
            ("🗺️ Navigate", "navigate to downtown"),
            ("🌡️ Temperature", "set temperature to 72"),
            ("🎵 Music", "play jazz music"),
            ("🔧 Status", "status")
        ]
        
        for label, cmd in quick_commands:
            btn = tk.Button(left_panel, text=label, 
                          command=lambda c=cmd: self.send_quick_command(c),
                          font=('Arial', 10),
                          bg='#2d2d44', fg='#e0e0e0',
                          relief='flat', cursor='hand2',
                          height=1, width=20)
            btn.pack(pady=3)
        
        # Right panel
        right_panel = tk.Frame(main, bg='#16213e')
        right_panel.pack(side='left', fill='both', expand=True)
        
        # Transcription
        tk.Label(right_panel, text="📝 Live Transcription", font=('Arial', 16, 'bold'),
                bg='#16213e', fg='#e0e0e0').pack(anchor='w', pady=(0, 10))
        
        self.transcript_area = scrolledtext.ScrolledText(right_panel, 
                                                         font=('Consolas', 11),
                                                         bg='#0f0f23', 
                                                         fg='#e0e0e0',
                                                         insertbackground='white',
                                                         height=12,
                                                         wrap='word')
        self.transcript_area.pack(fill='both', expand=True, pady=(0, 10))
        self.transcript_area.insert('1.0', "🚀 Initializing...\n")
        self.transcript_area.config(state='disabled')
        
        # Response
        tk.Label(right_panel, text="💬 Assistant Response", font=('Arial', 16, 'bold'),
                bg='#16213e', fg='#e0e0e0').pack(anchor='w', pady=(0, 10))
        
        self.response_area = scrolledtext.ScrolledText(right_panel, 
                                                       font=('Consolas', 11),
                                                       bg='#0f0f23', 
                                                       fg='#4ecdc4',
                                                       insertbackground='white',
                                                       height=5,
                                                       wrap='word')
        self.response_area.pack(fill='both', expand=True)
        self.response_area.insert('1.0', "🤖 Waiting for commands...\n")
        self.response_area.config(state='disabled')
    
    def update_vehicle_display(self):
        for widget in self.vehicle_frame.winfo_children():
            widget.destroy()
        
        state = self.vehicle_state
        info = [
            f"🌡️ Temp: {state['temperature']}°F",
            f"⛽ Fuel: {state['fuel_level']}%",
            f"🔋 Battery: {state['battery']}%",
            f"📍 Dest: {state['destination'] or 'None'}"
        ]
        
        for line in info:
            label = tk.Label(self.vehicle_frame, text=line, 
                           font=('Arial', 10), bg='#16213e', fg='#aaa')
            label.pack(anchor='w', pady=2)
    
    def toggle_listening(self):
        if not self.is_listening:
            self.start_listening()
        else:
            self.stop_listening()
    
    def start_listening(self):
        """Start audio stream"""
        if self.device_index is None:
            messagebox.showerror("Error", "No microphone found!")
            return
        
        try:
            print("🎤 Opening audio stream...")
            
            self.stream = self.p.open(
                format=pyaudio.paInt16,
                channels=1,
                rate=16000,
                input=True,
                input_device_index=self.device_index,
                frames_per_buffer=4096
            )
            
            print("✅ Stream opened!")
            
            self.is_listening = True
            self.listen_btn.config(text="⏹ Stop Listening", bg='#ff6b6b')
            self.update_status("🎤 Listening...", "#00ff88")
            self.add_transcript("🎤 Started listening...\n")
            
            # Reset recognizer
            self.recognizer = vosk.KaldiRecognizer(self.model, 16000)
            
            # Start listening thread
            self.listening_thread = threading.Thread(target=self.listen_loop, daemon=True)
            self.listening_thread.start()
            
        except Exception as e:
            messagebox.showerror("Error", f"Failed to start: {e}")
    
    def listen_loop(self):
        """Main listening loop with proper Vosk processing"""
        print("🔊 Listening loop started")
        
        # Use a separate recognizer for this session
        recognizer = vosk.KaldiRecognizer(self.model, 16000)
        
        while self.is_listening:
            try:
                if self.stream is None:
                    print("⚠️ Stream lost, reopening...")
                    self.reopen_stream()
                    continue
                
                # Read audio data
                data = self.stream.read(4096, exception_on_overflow=False)
                
                if data:
                    # Process with Vosk
                    if recognizer.AcceptWaveform(data):
                        result = json.loads(recognizer.Result())
                        text = result.get("text", "")
                        if text:
                            print(f"📝 Recognized: {text}")
                            self.root.after(0, lambda t=text: self.process_voice(t))
                
            except Exception as e:
                print(f"❌ Loop error: {e}")
                time.sleep(0.1)
                continue
        
        print("🔊 Listening loop ended")
    
    def reopen_stream(self):
        """Reopen audio stream"""
        try:
            if self.stream:
                try:
                    self.stream.stop_stream()
                    self.stream.close()
                except:
                    pass
                self.stream = None
            
            self.stream = self.p.open(
                format=pyaudio.paInt16,
                channels=1,
                rate=16000,
                input=True,
                input_device_index=self.device_index,
                frames_per_buffer=4096
            )
            return True
        except Exception as e:
            print(f"❌ Reopen failed: {e}")
            return False
    
    def stop_listening(self):
        """Stop audio stream"""
        self.is_listening = False
        
        if self.stream:
            try:
                self.stream.stop_stream()
                self.stream.close()
            except:
                pass
            self.stream = None
        
        self.listen_btn.config(text="🎤 Start Listening", bg='#e94560')
        self.update_status("⏹ Stopped", "#ff4444")
        self.add_transcript("⏹ Stopped listening.\n")
    
    def process_voice(self, text):
        """Process voice command"""
        self.add_transcript(f"📝 You: {text}\n")
        
        response = self.process_command(text)
        self.add_response(f"🤖 Assistant: {response}\n")
        
        try:
            if self.tts:
                self.tts.say(response)
                self.tts.runAndWait()
        except Exception as e:
            print(f"TTS error: {e}")
        
        self.update_vehicle_display()
    
    def process_command(self, text):
        """Process commands"""
        text_lower = text.lower()
        
        if "exit" in text_lower or "goodbye" in text_lower:
            self.root.after(0, self.on_close)
            return "👋 Goodbye! Safe driving!"
        
        if "navigate" in text_lower or "go to" in text_lower:
            match = re.search(r"(?:navigate to|go to)\s+(.+)", text_lower)
            if match:
                dest = match.group(1)
                self.vehicle_state['destination'] = dest
                return f"📍 Navigating to {dest}. Estimated arrival in 15 minutes."
            return "📍 Where would you like to go?"
        
        if "temperature" in text_lower or "temp" in text_lower:
            match = re.search(r"(\d+)", text_lower)
            if match:
                temp = int(match.group(1))
                if 60 <= temp <= 90:
                    self.vehicle_state['temperature'] = temp
                    return f"🌡️ Setting temperature to {temp}°F."
                return f"🌡️ Temperature {temp}°F is outside comfortable range."
            return f"🌡️ Current temperature is {self.vehicle_state['temperature']}°F."
        
        if "play" in text_lower:
            match = re.search(r"play\s+(.+)", text_lower)
            if match and len(match.group(1)) > 2:
                return f"🎵 Playing '{match.group(1)}'."
            return "🎵 What would you like to play?"
        
        if "status" in text_lower:
            state = self.vehicle_state
            return f"""🔧 Diagnostics:
    • Engine: {state['engine_status']}
    • Battery: {state['battery']}%
    • Fuel: {state['fuel_level']}%
    • Temperature: {state['temperature']}°F
    • Destination: {state['destination'] or 'Not set'}"""
        
        if "help" in text_lower:
            return """📋 Available commands:
    • Navigate to [place]
    • Set temperature to [number]
    • Play [song/artist]
    • Status/Diagnostics
    • Exit/Goodbye"""
        
        return "I didn't understand. Try: help, navigate, temperature, play, or status."
    
    def test_speaker(self):
        try:
            if self.tts:
                self.tts.say("Hello! This is a test.")
                self.tts.runAndWait()
                self.add_response("🔊 Speaker test complete!\n")
        except Exception as e:
            messagebox.showerror("Error", f"Speaker test failed: {e}")
    
    def send_quick_command(self, command):
        self.add_transcript(f"📝 Quick: {command}\n")
        response = self.process_command(command)
        self.add_response(f"🤖 Assistant: {response}\n")
        try:
            if self.tts:
                self.tts.say(response)
                self.tts.runAndWait()
        except:
            pass
        self.update_vehicle_display()
    
    def add_transcript(self, text):
        self.transcript_area.config(state='normal')
        self.transcript_area.insert('end', text)
        self.transcript_area.see('end')
        self.transcript_area.config(state='disabled')
    
    def add_response(self, text):
        self.response_area.config(state='normal')
        self.response_area.insert('end', text)
        self.response_area.see('end')
        self.response_area.config(state='disabled')
    
    def on_close(self):
        print("👋 Shutting down...")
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

def main():
    print("\n" + "=" * 60)
    print("    🚗 AUTOMOTIVE VOICE AGENT")
    print("=" * 60 + "\n")
    
    root = tk.Tk()
    app = AutomotiveVoiceAgentApp(root)
    root.mainloop()

if __name__ == "__main__":
    main()