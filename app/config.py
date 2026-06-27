"""
Configuration management with .env support
Reference: python-dotenv for environment variables
"""

import os
from pathlib import Path
from dotenv import load_dotenv
import json
import base64
from cryptography.fernet import Fernet
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC

# Load environment variables from .env file
load_dotenv()

class Config:
    """Configuration class with .env support"""
    
    # Project root
    PROJECT_ROOT = Path(__file__).parent.parent
    
    # ============================================================
    # MODEL PATHS
    # ============================================================
    MODELS_DIR = PROJECT_ROOT / "data" / "models"
    VOSK_MODEL_PATH = Path(os.getenv("VOSK_MODEL_PATH", "data/models/vosk-model-en-us-0.22"))
    WHISPER_MODEL_SIZE = os.getenv("WHISPER_MODEL_SIZE", "base")
    PORCUPINE_MODEL_PATH = Path(os.getenv("PORCUPINE_MODEL_PATH", "data/models/porcupine-wakeword"))
    
    # ============================================================
    # API KEYS
    # ============================================================
    OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
    ELEVENLABS_API_KEY = os.getenv("ELEVENLABS_API_KEY")
    GOOGLE_CLOUD_API_KEY = os.getenv("GOOGLE_CLOUD_API_KEY")
    GROQ_API_KEY = os.getenv("GROQ_API_KEY")
    ASSEMBLYAI_API_KEY = os.getenv("ASSEMBLYAI_API_KEY")
    DEEPGRAM_API_KEY = os.getenv("DEEPGRAM_API_KEY")
    
    # ============================================================
    # VOICE SETTINGS
    # ============================================================
    DEFAULT_LANGUAGE = os.getenv("DEFAULT_LANGUAGE", "en-US")
    SAMPLE_RATE = int(os.getenv("SAMPLE_RATE", 16000))
    CHUNK_SIZE = int(os.getenv("CHUNK_SIZE", 4096))
    SILENCE_THRESHOLD = int(os.getenv("SILENCE_THRESHOLD", 500))
    SILENCE_TIMEOUT = float(os.getenv("SILENCE_TIMEOUT", 2.0))
    MAX_RECORDING_DURATION = int(os.getenv("MAX_RECORDING_DURATION", 30))
    
    # ============================================================
    # TTS SETTINGS
    # ============================================================
    TTS_ENGINE = os.getenv("TTS_ENGINE", "pyttsx3")
    TTS_RATE = int(os.getenv("TTS_RATE", 150))
    TTS_VOLUME = float(os.getenv("TTS_VOLUME", 0.9))
    TTS_VOICE_ID = os.getenv("TTS_VOICE_ID")
    ELEVENLABS_VOICE_ID = os.getenv("ELEVENLABS_VOICE_ID", "21m00Tcm4TlvDq8ikWAM")
    
    # ============================================================
    # WAKE WORD SETTINGS
    # ============================================================
    WAKE_WORD_ENABLED = os.getenv("WAKE_WORD_ENABLED", "true").lower() == "true"
    WAKE_WORDS = [w.strip() for w in os.getenv("WAKE_WORDS", "hey_jarvis,automotive").split(",")]
    WAKE_WORD_SENSITIVITY = float(os.getenv("WAKE_WORD_SENSITIVITY", 0.5))
    
    # ============================================================
    # VEHICLE SETTINGS
    # ============================================================
    VEHICLE_SIMULATION = os.getenv("VEHICLE_SIMULATION", "true").lower() == "true"
    VEHICLE_TYPE = os.getenv("VEHICLE_TYPE", "sedan")
    VEHICLE_TEMPERATURE = int(os.getenv("VEHICLE_TEMPERATURE", 72))
    VEHICLE_FUEL_LEVEL = int(os.getenv("VEHICLE_FUEL_LEVEL", 85))
    VEHICLE_BATTERY = int(os.getenv("VEHICLE_BATTERY", 92))
    VEHICLE_ODOMETER = int(os.getenv("VEHICLE_ODOMETER", 12450))
    VEHICLE_TIRE_PRESSURE = int(os.getenv("VEHICLE_TIRE_PRESSURE", 32))
    
    # ============================================================
    # RASA SETTINGS
    # ============================================================
    RASA_ENABLED = os.getenv("RASA_ENABLED", "false").lower() == "true"
    RASA_SERVER_URL = os.getenv("RASA_SERVER_URL", "http://localhost:5005")
    RASA_ACTION_SERVER_URL = os.getenv("RASA_ACTION_SERVER_URL", "http://localhost:5055")
    RASA_TOKEN = os.getenv("RASA_TOKEN")
    
    # ============================================================
    # LLM SETTINGS
    # ============================================================
    LLM_PROVIDER = os.getenv("LLM_PROVIDER", "ollama")
    OLLAMA_SERVER_URL = os.getenv("OLLAMA_SERVER_URL", "http://localhost:11434")
    OLLAMA_MODEL = os.getenv("OLLAMA_MODEL", "llama2")
    OPENAI_MODEL = os.getenv("OPENAI_MODEL", "gpt-3.5-turbo")
    LLM_MAX_TOKENS = int(os.getenv("LLM_MAX_TOKENS", 150))
    LLM_TEMPERATURE = float(os.getenv("LLM_TEMPERATURE", 0.7))
    
    # ============================================================
    # LOGGING SETTINGS
    # ============================================================
    LOG_LEVEL = os.getenv("LOG_LEVEL", "INFO")
    LOG_FILE = PROJECT_ROOT / os.getenv("LOG_FILE", "data/logs/app.log")
    LOG_FORMAT = os.getenv("LOG_FORMAT", "%(asctime)s - %(name)s - %(levelname)s - %(message)s")
    AUDIT_LOG_ENABLED = os.getenv("AUDIT_LOG_ENABLED", "true").lower() == "true"
    AUDIT_LOG_FILE = PROJECT_ROOT / os.getenv("AUDIT_LOG_FILE", "data/logs/audit.log")
    
    # ============================================================
    # SECURITY SETTINGS
    # ============================================================
    ENCRYPTION_ENABLED = os.getenv("ENCRYPTION_ENABLED", "true").lower() == "true"
    ENCRYPTION_KEY_PATH = PROJECT_ROOT / os.getenv("ENCRYPTION_KEY_PATH", "data/keys/encryption.key")
    SESSION_TIMEOUT = int(os.getenv("SESSION_TIMEOUT", 30))
    HTTPS_ENABLED = os.getenv("HTTPS_ENABLED", "false").lower() == "true"
    SSL_CERT_PATH = PROJECT_ROOT / os.getenv("SSL_CERT_PATH", "data/certs/cert.pem")
    SSL_KEY_PATH = PROJECT_ROOT / os.getenv("SSL_KEY_PATH", "data/certs/key.pem")
    
    # ============================================================
    # WEB UI SETTINGS
    # ============================================================
    WEB_UI_ENABLED = os.getenv("WEB_UI_ENABLED", "true").lower() == "true"
    WEB_HOST = os.getenv("WEB_HOST", "0.0.0.0")
    WEB_PORT = int(os.getenv("WEB_PORT", 5000))
    WEBSOCKET_ENABLED = os.getenv("WEBSOCKET_ENABLED", "true").lower() == "true"
    WEBSOCKET_PORT = int(os.getenv("WEBSOCKET_PORT", 5001))
    
    # ============================================================
    # DATABASE SETTINGS
    # ============================================================
    DATABASE_TYPE = os.getenv("DATABASE_TYPE", "sqlite")
    SQLITE_PATH = PROJECT_ROOT / os.getenv("SQLITE_PATH", "data/database/voice_agent.db")
    POSTGRES_HOST = os.getenv("POSTGRES_HOST", "localhost")
    POSTGRES_PORT = int(os.getenv("POSTGRES_PORT", 5432))
    POSTGRES_DB = os.getenv("POSTGRES_DB", "voice_agent")
    POSTGRES_USER = os.getenv("POSTGRES_USER", "voice_agent_user")
    POSTGRES_PASSWORD = os.getenv("POSTGRES_PASSWORD")
    MONGODB_URI = os.getenv("MONGODB_URI", "mongodb://localhost:27017")
    MONGODB_DB = os.getenv("MONGODB_DB", "voice_agent")
    
    # ============================================================
    # PERFORMANCE SETTINGS
    # ============================================================
    THREAD_COUNT = int(os.getenv("THREAD_COUNT", 4))
    QUEUE_SIZE = int(os.getenv("QUEUE_SIZE", 100))
    GPU_ENABLED = os.getenv("GPU_ENABLED", "false").lower() == "true"
    BATCH_SIZE = int(os.getenv("BATCH_SIZE", 16))
    
    # ============================================================
    # FEATURE FLAGS
    # ============================================================
    OFFLINE_MODE = os.getenv("OFFLINE_MODE", "true").lower() == "true"
    VAD_ENABLED = os.getenv("VAD_ENABLED", "true").lower() == "true"
    NOISE_CANCELLATION_ENABLED = os.getenv("NOISE_CANCELLATION_ENABLED", "false").lower() == "true"
    REAL_TIME_DISPLAY = os.getenv("REAL_TIME_DISPLAY", "true").lower() == "true"
    COMMAND_HISTORY_ENABLED = os.getenv("COMMAND_HISTORY_ENABLED", "true").lower() == "true"
    COMMAND_HISTORY_SIZE = int(os.getenv("COMMAND_HISTORY_SIZE", 100))
    CONVERSATION_CONTEXT_ENABLED = os.getenv("CONVERSATION_CONTEXT_ENABLED", "true").lower() == "true"
    CONTEXT_MEMORY_SIZE = int(os.getenv("CONTEXT_MEMORY_SIZE", 10))
    
    # ============================================================
    # INTEGRATION SERVICES
    # ============================================================
    SPOTIFY_CLIENT_ID = os.getenv("SPOTIFY_CLIENT_ID")
    SPOTIFY_CLIENT_SECRET = os.getenv("SPOTIFY_CLIENT_SECRET")
    SPOTIFY_REDIRECT_URI = os.getenv("SPOTIFY_REDIRECT_URI", "http://localhost:8888/callback")
    GOOGLE_MAPS_API_KEY = os.getenv("GOOGLE_MAPS_API_KEY")
    WEATHER_API_KEY = os.getenv("WEATHER_API_KEY")
    WEATHER_API_URL = os.getenv("WEATHER_API_URL", "https://api.openweathermap.org/data/2.5")
    
    # ============================================================
    # DEVELOPMENT SETTINGS
    # ============================================================
    DEBUG = os.getenv("DEBUG", "false").lower() == "true"
    TEST_MODE = os.getenv("TEST_MODE", "false").lower() == "true"
    MOCK_VEHICLE_SERVICES = os.getenv("MOCK_VEHICLE_SERVICES", "false").lower() == "true"
    MOCK_LLM_SERVICES = os.getenv("MOCK_LLM_SERVICES", "false").lower() == "true"
    MOCK_STT_SERVICES = os.getenv("MOCK_STT_SERVICES", "false").lower() == "true"
    
    # ============================================================
    # ADDITIONAL SETTINGS
    # ============================================================
    TIMEZONE = os.getenv("TIMEZONE", "UTC")
    LOCALE = os.getenv("LOCALE", "en_US.UTF-8")
    USER_DATA_DIR = PROJECT_ROOT / os.getenv("USER_DATA_DIR", "data/users")
    MAX_UPLOAD_SIZE = int(os.getenv("MAX_UPLOAD_SIZE", 50))
    
    @classmethod
    def ensure_directories(cls):
        """Create all necessary directories"""
        directories = [
            cls.MODELS_DIR,
            cls.LOG_FILE.parent,
            cls.AUDIT_LOG_FILE.parent,
            cls.ENCRYPTION_KEY_PATH.parent,
            cls.SSL_CERT_PATH.parent,
            cls.SQLITE_PATH.parent,
            cls.USER_DATA_DIR,
            cls.PROJECT_ROOT / "data" / "cache",
            cls.PROJECT_ROOT / "data" / "configs",
        ]
        for directory in directories:
            directory.mkdir(parents=True, exist_ok=True)
    
    @classmethod
    def get_encryption_key(cls):
        """Get or generate encryption key"""
        if not cls.ENCRYPTION_ENABLED:
            return None
        
        if cls.ENCRYPTION_KEY_PATH.exists():
            with open(cls.ENCRYPTION_KEY_PATH, 'rb') as f:
                key = f.read()
        else:
            key = Fernet.generate_key()
            cls.ENCRYPTION_KEY_PATH.parent.mkdir(parents=True, exist_ok=True)
            with open(cls.ENCRYPTION_KEY_PATH, 'wb') as f:
                f.write(key)
        
        return key
    
    @classmethod
    def encrypt_data(cls, data: str) -> str:
        """Encrypt sensitive data"""
        if not cls.ENCRYPTION_ENABLED:
            return data
        
        key = cls.get_encryption_key()
        f = Fernet(key)
        encrypted = f.encrypt(data.encode())
        return base64.urlsafe_b64encode(encrypted).decode()
    
    @classmethod
    def decrypt_data(cls, encrypted_data: str) -> str:
        """Decrypt sensitive data"""
        if not cls.ENCRYPTION_ENABLED:
            return encrypted_data
        
        key = cls.get_encryption_key()
        f = Fernet(key)
        decrypted = f.decrypt(base64.urlsafe_b64decode(encrypted_data))
        return decrypted.decode()
    
    @classmethod
    def to_dict(cls):
        """Convert configuration to dictionary (for logging)"""
        # Filter out sensitive data
        sensitive_keys = [
            'OPENAI_API_KEY', 'ELEVENLABS_API_KEY', 'GOOGLE_CLOUD_API_KEY',
            'GROQ_API_KEY', 'ASSEMBLYAI_API_KEY', 'DEEPGRAM_API_KEY',
            'RASA_TOKEN', 'POSTGRES_PASSWORD', 'SPOTIFY_CLIENT_SECRET'
        ]
        
        return {
            key: ("***REDACTED***" if key in sensitive_keys and getattr(cls, key) else getattr(cls, key))
            for key in dir(cls)
            if not key.startswith('_') and not callable(getattr(cls, key))
        }

# Ensure directories exist on import
Config.ensure_directories()