"""
This file loads environment variables from .env file.
Import this at the top of any file that needs API keys.
"""
from dotenv import load_dotenv
load_dotenv()  # This reads the .env file and loads GROQ_API_KEY
