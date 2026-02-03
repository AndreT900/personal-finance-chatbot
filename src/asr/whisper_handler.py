import os
from pathlib import Path
from typing import Optional, Union
import logging

logger = logging.getLogger(__name__)


class WhisperHandler:
    """Handler for speech-to-text using Whisper"""
    
    def __init__(self, provider: str = "local", model_size: str = "base", language: str = "it"):
        """
        Initialize Whisper handler
        
        Args:
            provider: 'local' for faster-whisper or 'openai' for API
            model_size: Model size (tiny, base, small, medium, large) for local
            language: Language code (default: it for Italian)
        """
        self.provider = provider
        self.model_size = model_size
        self.language = language
        self.model = None
        
        if provider == "local":
            self._init_local_model()
        elif provider == "openai":
            self._init_openai_client()
        else:
            raise ValueError(f"Unknown ASR provider: {provider}")
    
    def _init_local_model(self):
        """Initialize local faster-whisper model"""
        try:
            from faster_whisper import WhisperModel
            logger.info(f"Loading local Whisper model: {self.model_size}")
            self.model = WhisperModel(self.model_size, device="cpu", compute_type="int8")
            logger.info("Local Whisper model loaded successfully")
        except ImportError:
            logger.error("faster-whisper not installed. Install with: pip install faster-whisper")
            raise
        except Exception as e:
            logger.error(f"Error loading Whisper model: {e}")
            raise
    
    def _init_openai_client(self):
        """Initialize OpenAI API client"""
        try:
            from openai import OpenAI
            api_key = os.getenv("OPENAI_API_KEY")
            if not api_key:
                raise ValueError("OPENAI_API_KEY not found in environment variables")
            self.client = OpenAI(api_key=api_key)
            logger.info("OpenAI Whisper client initialized")
        except ImportError:
            logger.error("openai package not installed. Install with: pip install openai")
            raise
    
    def transcribe(self, audio_path: Union[str, Path]) -> str:
        """
        Transcribe audio file to text
        
        Args:
            audio_path: Path to audio file
            
        Returns:
            Transcribed text
        """
        audio_path = Path(audio_path)
        
        if not audio_path.exists():
            raise FileNotFoundError(f"Audio file not found: {audio_path}")
        
        logger.info(f"Transcribing audio file: {audio_path}")
        
        if self.provider == "local":
            return self._transcribe_local(audio_path)
        elif self.provider == "openai":
            return self._transcribe_openai(audio_path)
    
    def _transcribe_local(self, audio_path: Path) -> str:
        """Transcribe using local faster-whisper"""
        try:
            segments, info = self.model.transcribe(
                str(audio_path),
                language=self.language,
                beam_size=5
            )
            
            # Combine all segments
            text = " ".join([segment.text for segment in segments])
            
            logger.info(f"Transcription completed. Detected language: {info.language} (confidence: {info.language_probability:.2f})")
            return text.strip()
            
        except Exception as e:
            logger.error(f"Error during local transcription: {e}")
            raise
    
    def _transcribe_openai(self, audio_path: Path) -> str:
        """Transcribe using OpenAI Whisper API"""
        try:
            with open(audio_path, "rb") as audio_file:
                transcript = self.client.audio.transcriptions.create(
                    model="whisper-1",
                    file=audio_file,
                    language=self.language
                )
            
            logger.info("OpenAI transcription completed")
            return transcript.text.strip()
            
        except Exception as e:
            logger.error(f"Error during OpenAI transcription: {e}")
            raise
    
    def transcribe_from_microphone(self, duration: int = 5, sample_rate: int = 16000) -> str:
        """
        Record audio from microphone and transcribe
        
        Args:
            duration: Recording duration in seconds
            sample_rate: Sample rate in Hz
            
        Returns:
            Transcribed text
        """
        try:
            import sounddevice as sd
            import soundfile as sf
            import tempfile
            
            logger.info(f"Recording for {duration} seconds...")
            
            # Record audio
            recording = sd.rec(
                int(duration * sample_rate),
                samplerate=sample_rate,
                channels=1,
                dtype='float32'
            )
            sd.wait()
            
            # Save to temporary file
            with tempfile.NamedTemporaryFile(suffix=".wav", delete=False) as tmp_file:
                sf.write(tmp_file.name, recording, sample_rate)
                temp_path = tmp_file.name
            
            # Transcribe
            text = self.transcribe(temp_path)
            
            # Cleanup
            os.unlink(temp_path)
            
            return text
            
        except ImportError:
            logger.error("sounddevice or soundfile not installed")
            raise
        except Exception as e:
            logger.error(f"Error recording from microphone: {e}")
            raise
