import os
import sys
import wave
import urllib.request
import logging
from typing import List

logger = logging.getLogger("IAC-Engine.AudioEngine")

# Models cache directory
MODELS_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(__file__))), "models", "piper")
MODEL_NAME = "en_US-amy-medium"
ONNX_URL = f"https://huggingface.co/rhasspy/piper-voices/resolve/v1.0.0/en/en_US/amy/medium/{MODEL_NAME}.onnx"
JSON_URL = f"https://huggingface.co/rhasspy/piper-voices/resolve/v1.0.0/en/en_US/amy/medium/{MODEL_NAME}.onnx.json"

BG_MUSIC_URL = "https://www.soundhelix.com/examples/mp3/SoundHelix-Song-1.mp3"
BG_MUSIC_PATH = os.path.join(MODELS_DIR, "background_music.mp3")

def download_file(url: str, dest_path: str):
    """Download a file with progress logging, bypassing user-agent blocks."""
    os.makedirs(os.path.dirname(dest_path), exist_ok=True)
    if os.path.exists(dest_path):
        logger.info(f"File already exists: {dest_path}")
        return
    
    logger.info(f"Downloading {url} to {dest_path}...")
    try:
        req = urllib.request.Request(
            url, 
            headers={'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/122.0.0.0 Safari/537.36'}
        )
        with urllib.request.urlopen(req) as response, open(dest_path, 'wb') as out_file:
            out_file.write(response.read())
        logger.info(f"Successfully downloaded {dest_path}")
    except Exception as e:
        logger.error(f"Failed to download {url}: {e}")
        raise

class AudioEngine:
    @staticmethod
    def init_piper() -> str:
        """Ensures voice models are downloaded and returns the path to the model."""
        onnx_path = os.path.join(MODELS_DIR, f"{MODEL_NAME}.onnx")
        json_path = os.path.join(MODELS_DIR, f"{MODEL_NAME}.onnx.json")
        
        # Download files if they don't exist
        download_file(ONNX_URL, onnx_path)
        download_file(JSON_URL, json_path)
        
        # Download background music if missing
        download_file(BG_MUSIC_URL, BG_MUSIC_PATH)
        
        return onnx_path

    @staticmethod
    def generate_voiceover(text: str, output_wav_path: str):
        """Generates female voiceover wav file for a text script using Piper TTS."""
        onnx_path = AudioEngine.init_piper()
        
        logger.info(f"Generating TTS for: '{text}' -> {output_wav_path}")
        try:
            from piper import PiperVoice
            voice = PiperVoice.load(onnx_path)
            
            with wave.open(output_wav_path, "wb") as wav_file:
                voice.synthesize_wav(text, wav_file)
            
            logger.info("Voiceover WAV generated successfully.")
        except Exception as e:
            logger.error(f"Error in Piper TTS synthesis: {e}")
            # Fallback to creating a dummy wave file if something fails
            logger.warning("Falling back to empty/dummy wave creation.")
            with wave.open(output_wav_path, "wb") as wav_file:
                wav_file.setnchannels(1)
                wav_file.setsampwidth(2)
                wav_file.setframerate(22050)
                # Write 2.5 seconds of silence
                wav_file.writeframes(b'\x00' * (22050 * 2 * 2))
