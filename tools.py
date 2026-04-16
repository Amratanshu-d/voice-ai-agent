"""
tools.py — Tool Execution Module
Performs the actual actions based on detected intent:
- Create files/folders
- Write code to files
- Summarize text
- General chat
All file operations are restricted to the output/ folder for safety.
"""

import os
import re
from pathlib import Path
from groq import Groq

client = Groq(api_key=os.environ.get("GROQ_API_KEY"))

# ── SAFETY: All files go here only ──
OUTPUT_DIR = Path("output")
OUTPUT_DIR.mkdir(exist_ok=True)


# ─────────────────────────────────────────────
# MAIN ROUTER FUNCTION
# ─────────────────────────────────────────────

def execute_tool(intent: str, details: str, original_text: str):
    """
    Routes to the correct tool based on intent.
    
    Returns:
        (action_taken: str, output: str)
    """
    if intent == "create_file":
        return create_file(details, original_text)
    
    elif intent == "write_code":
        return write_code(details, original_text)
    
    elif intent == "summarize":
        return summarize_text(details, original_text)
    
    else:  # general_chat
        return general_chat(original_text)


# ─────────────────────────────────────────────
# TOOL 1: CREATE FILE
# ─────────────────────────────────────────────

def create_file(details: str, original_text: str):
    """Creates an empty file in the output/ folder."""
    try:
        filename = get_filename_from_llm(details, default_ext="txt")
        filepath = OUTPUT_DIR / filename
        filepath.touch()  # Creates empty file
        
        action = f"Created empty file: output/{filename}"
        output = (
            f"✅ File Created Successfully!\n\n"
            f"📄 Filename: {filename}\n"
            f"📁 Location: output/{filename}\n\n"
            f"The file is empty and ready for use."
        )
        return action, output
    
    except Exception as e:
        return "File creation failed", f"❌ Error creating file: {str(e)}"


# ─────────────────────────────────────────────
# TOOL 2: WRITE CODE
# ─────────────────────────────────────────────

def write_code(details: str, original_text: str):
    """Generates code using LLM and saves it to a file."""
    try:
        # Ask LLM to generate the code
        code_prompt = f"""Write clean, working, well-commented code for this request:

"{original_text}"

Requirements:
- Write production-quality code
- Add helpful comments
- Handle edge cases
- Make it complete and runnable

Return ONLY the code. No explanations. No markdown. No backticks. Just pure code."""

        response = client.chat.completions.create(
            model="llama-3.3-70b-versatile",
            messages=[{"role": "user", "content": code_prompt}],
            temperature=0.2,
            max_tokens=1500,
        )
        
        code = response.choices[0].message.content.strip()
        
        # Clean up any markdown that slipped through
        code = re.sub(r"```\w*\n?", "", code).strip()
        
        # Get filename
        filename = get_filename_from_llm(details, default_ext="py")
        filepath = OUTPUT_DIR / filename
        filepath.write_text(code, encoding="utf-8")
        
        action = f"Generated code and saved to: output/{filename}"
        output = (
            f"✅ Code Generated & Saved!\n\n"
            f"📄 File: output/{filename}\n"
            f"📏 Lines of code: {len(code.splitlines())}\n\n"
            f"─── Code Preview ───\n\n{code}"
        )
        return action, output
    
    except Exception as e:
        return "Code generation failed", f"❌ Error generating code: {str(e)}"


# ─────────────────────────────────────────────
# TOOL 3: SUMMARIZE
# ─────────────────────────────────────────────

def summarize_text(details: str, original_text: str):
    """Summarizes text or a topic using LLM."""
    try:
        summary_prompt = f"""The user asked: "{original_text}"

Please provide a clear, concise summary. If they mentioned a specific topic, 
summarize that topic. Structure it as:

📌 Main Points:
• Point 1
• Point 2
• Point 3

💡 Key Takeaway:
[One sentence conclusion]"""

        response = client.chat.completions.create(
            model="llama-3.3-70b-versatile",
            messages=[{"role": "user", "content": summary_prompt}],
            temperature=0.3,
            max_tokens=500,
        )
        
        summary = response.choices[0].message.content.strip()
        
        # Save summary to file
        filepath = OUTPUT_DIR / "summary.txt"
        filepath.write_text(summary, encoding="utf-8")
        
        action = "Text summarized and saved to: output/summary.txt"
        output = f"✅ Summary Generated!\n\n{summary}"
        return action, output
    
    except Exception as e:
        return "Summarization failed", f"❌ Error: {str(e)}"


# ─────────────────────────────────────────────
# TOOL 4: GENERAL CHAT
# ─────────────────────────────────────────────

def general_chat(original_text: str):
    """Handles general conversation and questions."""
    try:
        system_msg = """You are a helpful AI assistant. 
Answer clearly and concisely. Be friendly and professional.
If you don't know something, say so honestly."""

        response = client.chat.completions.create(
            model="llama-3.3-70b-versatile",
            messages=[
                {"role": "system", "content": system_msg},
                {"role": "user", "content": original_text},
            ],
            temperature=0.7,
            max_tokens=500,
        )
        
        reply = response.choices[0].message.content.strip()
        
        action = "Responded to general chat query"
        return action, reply
    
    except Exception as e:
        return "Chat failed", f"❌ Error: {str(e)}"


# ─────────────────────────────────────────────
# HELPER: Generate filename using LLM
# ─────────────────────────────────────────────

def get_filename_from_llm(details: str, default_ext: str = "txt") -> str:
    """Asks LLM to suggest an appropriate filename."""
    try:
        prompt = f"""Based on this description: "{details}"
Suggest a short filename with the correct extension.
Examples: retry_function.py, calculator.js, notes.txt, data_processor.py

Rules:
- Use snake_case (no spaces, use underscores)
- Include the file extension
- Keep it under 30 characters
- Respond with ONLY the filename, nothing else"""

        response = client.chat.completions.create(
            model="llama-3.3-70b-versatile",
            messages=[{"role": "user", "content": prompt}],
            temperature=0.1,
            max_tokens=30,
        )
        
        filename = response.choices[0].message.content.strip()
        filename = filename.replace("```", "").replace("`", "").strip()
        
        # Validate: no spaces, no slashes, reasonable length
        if (not filename or 
            " " in filename or 
            "/" in filename or 
            "\\" in filename or 
            len(filename) > 50):
            return f"output_file.{default_ext}"
        
        return filename
    
    except Exception:
        return f"output_file.{default_ext}"