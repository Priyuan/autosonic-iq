"""
Test Vosk STT functionality
Reference: Vosk test examples
"""

import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent))

from app.config import Config
from voice_services.speech_to_text.vosk_stt import VoskSTT

def test_microphone_stt():
    """Test microphone STT"""
    print("🎤 Testing microphone STT...")
    
    stt = VoskSTT(
        model_path=Config.VOSK_MODEL_PATH,
        sample_rate=16000
    )
    
    # Set callback for results
    def on_result(text):
        print(f"Result: {text}")
    
    stt.result_callback = on_result
    
    # Start listening
    print("Speak something... (5 seconds)")
    stt.start_stream()
    
    # Process for 5 seconds
    import time
    start_time = time.time()
    while time.time() - start_time < 5:
        stt.process_audio()
    
    stt.stop()
    print("✅ Test complete")

if __name__ == "__main__":
    test_microphone_stt()