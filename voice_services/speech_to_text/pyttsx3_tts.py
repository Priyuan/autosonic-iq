"""
pyttsx3 offline text-to-speech implementation
Reference: pyttsx3 documentation
"""

import pyttsx3
import threading

class Pyttsx3TTS:
    def __init__(self, rate: int = 150, volume: float = 0.9, voice_id: str = None):
        """
        Initialize pyttsx3 TTS engine
        Reference: pyttsx3 official documentation
        """
        self.engine = pyttsx3.init()
        self.engine.setProperty('rate', rate)
        self.engine.setProperty('volume', volume)
        
        # Set voice if specified
        if voice_id:
            voices = self.engine.getProperty('voices')
            for voice in voices:
                if voice_id in voice.id:
                    self.engine.setProperty('voice', voice.id)
                    break
        
        self.is_speaking = False
        self.speak_queue = []
        self.lock = threading.Lock()
    
    def speak(self, text: str, async_mode: bool = True):
        """
        Convert text to speech
        Reference: pyttsx3 say method
        """
        if async_mode:
            threading.Thread(target=self._speak_thread, args=(text,)).start()
        else:
            self._speak_thread(text)
    
    def _speak_thread(self, text: str):
        """Internal thread for speaking"""
        with self.lock:
            self.is_speaking = True
            self.engine.say(text)
            self.engine.runAndWait()
            self.is_speaking = False
    
    def set_voice(self, voice_name: str):
        """Change TTS voice"""
        voices = self.engine.getProperty('voices')
        for voice in voices:
            if voice_name in voice.name:
                self.engine.setProperty('voice', voice.id)
                return True
        return False
    
    def set_rate(self, rate: int):
        """Set speech rate"""
        self.engine.setProperty('rate', rate)
    
    def set_volume(self, volume: float):
        """Set speech volume (0.0 to 1.0)"""
        self.engine.setProperty('volume', max(0, min(1.0, volume)))
    
    def stop(self):
        """Stop speaking immediately"""
        self.engine.stop()
        self.is_speaking = False