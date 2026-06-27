"""
Simple Automotive Voice Agent - Using Small Vosk Model
Single file, no complex imports
"""

import json
import re
import sys
from pathlib import Path

# Check if model exists
model_path = Path("data/models/vosk-model-small-en-us-0.15")
if not model_path.exists():
    print("❌ Model not found!")
    print("\nPlease download the small model first.")
    print("Run these commands in PowerShell:")
    print("  $url = 'https://alphacephei.com/vosk/models/vosk-model-small-en-us-0.15.zip'")
    print("  $output = 'data\\models\\vosk-model-small-en-us-0.15.zip'")
    print("  Invoke-WebRequest -Uri $url -OutFile $output -UseBasicParsing")
    print("  Expand-Archive -Path $output -DestinationPath data\\models\\ -Force")
    print("  Remove-Item $output")
    sys.exit(1)

print("✅ Model found!")

try:
    import pyaudio
    import vosk
    import pyttsx3
    print("✅ All dependencies loaded!")
except ImportError as e:
    print(f"❌ Missing dependency: {e}")
    sys.exit(1)

print("📦 Loading Vosk small model...")
model = vosk.Model(str(model_path))
recognizer = vosk.KaldiRecognizer(model, 16000)

print("🔊 Initializing TTS...")
tts = pyttsx3.init()
tts.setProperty('rate', 150)
tts.setProperty('volume', 0.9)

print("🎤 Opening microphone...")
p = pyaudio.PyAudio()
stream = p.open(
    format=pyaudio.paInt16,
    channels=1,
    rate=16000,
    input=True,
    frames_per_buffer=4096
)

# Vehicle state
vehicle_state = {
    'temperature': 72,
    'destination': None,
    'fuel_level': 85,
    'battery': 92
}

def process_command(text):
    """Process voice commands"""
    text_lower = text.lower()
    
    if "exit" in text_lower or "goodbye" in text_lower:
        return "Goodbye! Safe driving!", True
    
    if "navigate" in text_lower or "go to" in text_lower:
        match = re.search(r"(?:navigate to|go to)\s+(.+)", text_lower)
        if match:
            dest = match.group(1)
            vehicle_state['destination'] = dest
            return f"📍 Navigating to {dest}. Estimated arrival in 15 minutes.", False
        return "📍 Where would you like to go?", False
    
    if "temperature" in text_lower:
        match = re.search(r"(\d+)", text_lower)
        if match:
            temp = int(match.group(1))
            vehicle_state['temperature'] = temp
            return f"🌡️ Setting temperature to {temp}°F.", False
        return f"🌡️ Current temperature is {vehicle_state['temperature']}°F.", False
    
    if "play" in text_lower:
        match = re.search(r"play\s+(.+)", text_lower)
        if match and len(match.group(1)) > 2:
            return f"🎵 Playing '{match.group(1)}'.", False
        return "🎵 What would you like to play?", False
    
    if "status" in text_lower or "diagnostic" in text_lower:
        status = f"""🔧 Vehicle Diagnostics:
    • Engine: Normal
    • Battery: {vehicle_state['battery']}%
    • Fuel: {vehicle_state['fuel_level']}%
    • Temperature: {vehicle_state['temperature']}°F
    • Destination: {vehicle_state['destination'] or 'None'}"""
        return status, False
    
    return "I didn't understand. Try: navigate, temperature, play, or status.", False

print("\n" + "=" * 50)
print("🎤 Listening... Press Ctrl+C to stop")
print("Commands: navigate to [place], set temperature, play [song], status")
print("=" * 50)

try:
    while True:
        data = stream.read(4096, exception_on_overflow=False)
        if recognizer.AcceptWaveform(data):
            result = json.loads(recognizer.Result())
            text = result.get("text", "")
            
            if text:
                print(f"\n📝 You: {text}")
                response, should_exit = process_command(text)
                print(f"🤖 Assistant: {response}")
                tts.say(response)
                tts.runAndWait()
                if should_exit:
                    break
                print("\n🎤 Listening...")

except KeyboardInterrupt:
    print("\n\n👋 Goodbye!")
finally:
    stream.stop_stream()
    stream.close()
    p.terminate()
    print("✅ Clean shutdown complete!")