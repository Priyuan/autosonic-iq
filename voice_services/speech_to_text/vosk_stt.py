"""
Vosk offline speech-to-text implementation
Reference: Vosk GitHub repository
"""

import json
import queue
import threading
import time
from pathlib import Path
import pyaudio
from vosk import Model, KaldiRecognizer

class VoskSTT:
    def __init__(self, model_path: str, sample_rate: int = 16000):
        """
        Initialize Vosk STT with model
        Reference: Vosk official example
        """
        self.model_path = Path(model_path)
        if not self.model_path.exists():
            raise FileNotFoundError(f"Model not found at {model_path}")
        
        self.model = Model(str(self.model_path))
        self.sample_rate = sample_rate
        self.recognizer = KaldiRecognizer(self.model, sample_rate)
        
        # Audio streaming
        self.p = pyaudio.PyAudio()
        self.stream = None
        self.is_streaming = False
        
        # Audio queue for processing
        self.audio_queue = queue.Queue()
        self.running = False
        
        # Results
        self.partial_result = ""
        self.final_result = ""
        self.result_callback = None
        self.partial_callback = None
    
    def start_stream(self):
        """Start audio stream for continuous recognition"""
        self.stream = self.p.open(
            format=pyaudio.paInt16,
            channels=1,
            rate=self.sample_rate,
            input=True,
            frames_per_buffer=4096,
            stream_callback=self.audio_callback
        )
        self.is_streaming = True
        self.running = True
        self.stream.start_stream()
        return self.stream
    
    def audio_callback(self, in_data, frame_count, time_info, status):
        """Callback for PyAudio stream"""
        if self.running:
            self.audio_queue.put(in_data)
        return (None, pyaudio.paContinue)
    
    def process_audio(self):
        """Process audio from queue in background thread"""
        while self.running:
            try:
                data = self.audio_queue.get(timeout=0.5)
                
                if self.recognizer.AcceptWaveform(data):
                    result = json.loads(self.recognizer.Result())
                    self.final_result = result.get("text", "")
                    if self.result_callback:
                        self.result_callback(self.final_result)
                else:
                    result = json.loads(self.recognizer.PartialResult())
                    self.partial_result = result.get("partial", "")
                    if self.partial_callback:
                        self.partial_callback(self.partial_result)
            except queue.Empty:
                continue
            except Exception as e:
                print(f"Processing error: {e}")
    
    def transcribe_audio_file(self, audio_file_path: str) -> str:
        """
        Transcribe an audio file offline
        Reference: Vosk file transcription example
        """
        from vosk import SetLogLevel
        SetLogLevel(-1)
        
        wf = open(audio_file_path, "rb")
        recognizer = KaldiRecognizer(self.model, self.sample_rate)
        recognizer.SetWords(True)
        
        results = []
        while True:
            data = wf.read(4000)
            if len(data) == 0:
                break
            if recognizer.AcceptWaveform(data):
                result = json.loads(recognizer.Result())
                results.append(result.get("text", ""))
        
        wf.close()
        return " ".join(results)
    
    def stop(self):
        """Stop streaming and cleanup"""
        self.running = False
        if self.stream:
            self.stream.stop_stream()
            self.stream.close()
        if self.p:
            self.p.terminate()