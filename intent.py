"""
intent.py — Intent Classification Module
Uses Groq's LLaMA3 model to understand what the user wants to do.
"""

import os
import json
from groq import Groq

client = Groq(api_key=os.environ.get("GROQ_API_KEY"))


def classify_intent(text: str) -> dict:
    """
    Analyzes the transcribed text and returns the user's intent.
    
    Args:
        text: The transcribed speech text
    
    Returns:
        A dictionary like:
        {
            "intent": "write_code",
            "details": "Python retry function",
            "filename": "retry.py"
        }
    """
    
    prompt = f"""You are an intent classifier for a voice-controlled AI agent.

Analyze the user's command and classify it into ONE of these intents:

1. "create_file"  → User wants to create a new empty file or folder
2. "write_code"   → User wants to generate/write code in a file
3. "summarize"    → User wants to summarize some text or topic
4. "general_chat" → Any other question or conversation

User command: "{text}"

Respond ONLY with a valid JSON object. No extra text, no explanation, just JSON.

Format:
{{
  "intent": "write_code",
  "details": "short description of what to do",
  "filename": "suggested_name.py"
}}

Rules:
- "intent" must be exactly one of: create_file, write_code, summarize, general_chat
- "details" should be a short description (under 20 words)
- "filename" should be a valid filename if creating/writing a file (like "hello.py"), or null if not needed
- Do NOT add any text before or after the JSON
"""

    try:
        response = client.chat.completions.create(
            model="llama-3.3-70b-versatile",
            messages=[{"role": "user", "content": prompt}],
            temperature=0.1,      # Low temperature = more consistent/accurate
            max_tokens=200,
        )
        
        raw_response = response.choices[0].message.content.strip()
        
        # Clean up in case LLM added markdown code blocks
        raw_response = raw_response.replace("```json", "").replace("```", "").strip()
        
        # Parse JSON
        result = json.loads(raw_response)
        
        # Validate the intent value
        valid_intents = ["create_file", "write_code", "summarize", "general_chat"]
        if result.get("intent") not in valid_intents:
            result["intent"] = "general_chat"
        
        return result

    except json.JSONDecodeError:
        # If JSON parsing fails, default to general chat
        return {
            "intent": "general_chat",
            "details": text,
            "filename": None,
        }
    
    except Exception as e:
        print(f"Intent classification error: {e}")
        return {
            "intent": "general_chat",
            "details": text,
            "filename": None,
        }