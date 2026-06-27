"""
Test Vosk with CORRECT audio format
"""
import json
import sys
import time
import struct
from pathlib import Path
import pyaudio
import vosk

print("=" * 60)
print("🎤 VOSK CORRECT AUDIO TEST")
print("=" * 60)

# Check model
model_path = Path("data/models/vosk-model-small-en-us-0.15")
if not model_path.exists():
    print("❌ Model not found!")
    sys.exit(1)

print("✅ Model found")

# Load model with correct settings
print("📦 Loading model...")
model = vosk.Model(str(model_path))
# IMPORTANT: Set words=True for better accuracy
recognizer = vosk.KaldiRecognizer(model, 16000)
recognizer.SetWords(True)
print("✅ Model loaded")

# Setup audio with CORRECT settings
print("🎤 Initializing microphone...")
p = pyaudio.PyAudio()

# Find device with CORRECT sample rate
device_index = None
device_name = None
for i in range(p.get_device_count()):
    info = p.get_device_info_by_index(i)
    if info['maxInputChannels'] > 0:
        # Check if device supports 16000 Hz
        try:
            test = p.open(
                format=pyaudio.paInt16,
                channels=1,
                rate=16000,
                input=True,
                input_device_index=i,
                frames_per_buffer=4096
            )
            test.close()
            device_index = i
            device_name = info['name']
            print(f"✅ Using device {i}: {device_name}")
            break
        except Exception as e:
            print(f"❌ Device {i} failed: {e}")

if device_index is None:
    print("❌ No working microphone found!")
    sys.exit(1)

# Open stream with CORRECT settings
stream = p.open(
    format=pyaudio.paInt16,  # 16-bit audio
    channels=1,               # Mono
    rate=16000,              # 16kHz sample rate (Vosk requires this)
    input=True,
    input_device_index=device_index,
    frames_per_buffer=4096
)

print("\n🎤 Speak now! (Press Ctrl+C to stop)")
print("-" * 40)

# Buffer for accumulating audio
audio_buffer = b''
buffer_size = 16000 * 2  # 1 second of audio (16000 samples * 2 bytes)

try:
    while True:
        # Read audio data
        data = stream.read(4096, exception_on_overflow=False)
        
        # Accumulate audio
        audio_buffer += data
        
        # Process when we have enough data
        while len(audio_buffer) >= buffer_size:
            # Take a chunk of audio
            chunk = audio_buffer[:buffer_size]
            audio_buffer = audio_buffer[buffer_size:]
            
            # Process with Vosk
            if recognizer.AcceptWaveform(chunk):
                result = json.loads(recognizer.Result())
                text = result.get("text", "")
                if text:
                    print(f"📝 FINAL: {text}")
            else:
                # Show partial
                partial = json.loads(recognizer.PartialResult())
                partial_text = partial.get("partial", "")
                if partial_text:
                    print(f"\r🔍 PARTIAL: {partial_text}", end="", flush=True)

except KeyboardInterrupt:
    print("\n\n👋 Stopped")

finally:
    stream.stop_stream()
    stream.close()
    p.terminate()