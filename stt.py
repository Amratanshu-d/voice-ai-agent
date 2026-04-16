"""
stt.py — Speech-to-Text Module
Converts audio file to text using Groq's Whisper API.
Groq is used because it is free, fast, and works without a GPU.
"""

import config  # loads .env file
import os
from groq import Groq

# Create the Groq client (reads your API key from environment)
client = Groq(api_key=os.environ.get("GROQ_API_KEY"))


def transcribe(audio_path: str) -> str:
    """
    Takes an audio file path and returns the transcribed text.
    
    Args:
        audio_path: Path to the .wav or .mp3 file
    
    Returns:
        Transcribed text as a string
    """
    try:
        with open(audio_path, "rb") as audio_file:
            result = client.audio.transcriptions.create(
                model="whisper-large-v3",   # Best Whisper model on Groq
                file=audio_file,
                language="en",              # Set to "en" for English
                response_format="text",     # Return plain text
            )
        
        # Clean up the transcription
        transcription = str(result).strip()
        
        if not transcription:
            return "Could not understand the audio. Please speak clearly and try again."
        
        return transcription

    except FileNotFoundError:
        return "Error: Audio file not found. Please try recording again."
    
    except Exception as e:
        error_msg = str(e)
        
        # Helpful error messages for common issues
        if "API key" in error_msg or "authentication" in error_msg.lower():
            return "Error: Invalid Groq API key. Please check your GROQ_API_KEY in the .env file."
        elif "rate limit" in error_msg.lower():
            return "Error: Too many requests. Please wait a moment and try again."
        else:
            return f"Error transcribing audio: {error_msg}"
