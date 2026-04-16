import config  # loads .env file (your API keys)
import gradio as gr
from stt import transcribe
from intent import classify_intent
from tools import execute_tool

# This stores memory of all actions in the session
session_history = []

def process_audio(mic_audio, uploaded_audio):
    """Main function: takes audio, returns all results"""
    
    # Use mic audio first, then uploaded file
    audio = mic_audio or uploaded_audio
    
    if audio is None:
        return (
            "❌ No audio detected. Please record or upload audio.",
            "", "", "", "No history yet."
        )
    
    # ── STEP 1: Convert audio to text ──
    transcription = transcribe(audio)
    
    if transcription.startswith("Error"):
        return transcription, "", "", "", "No history yet."
    
    # ── STEP 2: Detect what the user wants ──
    intent_result = classify_intent(transcription)
    intent    = intent_result.get("intent", "general_chat")
    details   = intent_result.get("details", transcription)
    
    # Make intent label look nice
    intent_labels = {
        "create_file":  "📁 Create File",
        "write_code":   "💻 Write Code",
        "summarize":    "📋 Summarize Text",
        "general_chat": "💬 General Chat",
    }
    intent_display = intent_labels.get(intent, "💬 General Chat")
    
    # ── STEP 3: Do the actual action ──
    action_taken, final_output = execute_tool(intent, details, transcription)
    
    # ── STEP 4: Save to memory (session history) ──
    session_history.append({
        "transcription": transcription,
        "intent":        intent_display,
        "action":        action_taken,
        "output":        final_output,
    })
    
    # Format history nicely
    history_text = format_history(session_history)
    
    return transcription, intent_display, action_taken, final_output, history_text


def format_history(history):
    if not history:
        return "No actions yet."
    
    text = ""
    for i, item in enumerate(history, 1):
        text += f"### 🔹 Action {i}\n"
        text += f"**🎙️ You said:** {item['transcription']}\n\n"
        text += f"**🎯 Intent:** {item['intent']}\n\n"
        text += f"**⚡ Action:** {item['action']}\n\n"
        text += f"**✅ Output:** {item['output'][:200]}...\n\n" if len(item['output']) > 200 else f"**✅ Output:** {item['output']}\n\n"
        text += "---\n\n"
    return text


def clear_history():
    session_history.clear()
    return "History cleared! ✅"


# ── BUILD THE UI ──
with gr.Blocks(
    title="Voice AI Agent | Mem0 Assignment",
    theme=gr.themes.Soft(primary_hue="blue"),
    css="""
        .output-box textarea { font-size: 14px; }
        .title-text { text-align: center; }
        footer { display: none !important; }
    """
) as demo:

    gr.Markdown(
        """
        # 🎙️ Voice-Controlled Local AI Agent
        ### Built for Mem0 AI Internship Assignment
        **Record your voice or upload an audio file → AI will understand and act!**
        """
    )

    gr.Markdown("---")

    with gr.Row():
        # ── LEFT COLUMN: INPUT ──
        with gr.Column(scale=1):
            gr.Markdown("## 🎤 Input")

            mic_input = gr.Audio(
                sources=["microphone"],
                type="filepath",
                label="Option 1: Record from Microphone",
            )

            file_input = gr.Audio(
                sources=["upload"],
                type="filepath",
                label="Option 2: Upload Audio File (.wav / .mp3)",
            )

            process_btn = gr.Button(
                "🚀 Process Audio",
                variant="primary",
                size="lg",
            )

            gr.Markdown(
                """
                **💡 Try saying:**
                - *"Create a Python file with a hello world function"*
                - *"Write JavaScript code for a simple calculator"*
                - *"Summarize the benefits of machine learning"*
                - *"What is artificial intelligence?"*
                """
            )

        # ── RIGHT COLUMN: OUTPUT ──
        with gr.Column(scale=1):
            gr.Markdown("## 📊 Results")

            transcription_out = gr.Textbox(
                label="📝 Step 1 — Transcribed Text (what you said)",
                placeholder="Your speech will appear here...",
                interactive=False,
                elem_classes=["output-box"],
            )

            intent_out = gr.Textbox(
                label="🎯 Step 2 — Detected Intent (what you want)",
                placeholder="Intent will appear here...",
                interactive=False,
            )

            action_out = gr.Textbox(
                label="⚡ Step 3 — Action Taken",
                placeholder="Action will appear here...",
                interactive=False,
            )

            output_out = gr.Textbox(
                label="✅ Step 4 — Final Output / Result",
                placeholder="Output will appear here...",
                lines=6,
                interactive=False,
                elem_classes=["output-box"],
            )

    gr.Markdown("---")

    # ── MEMORY SECTION ──
    with gr.Row():
        with gr.Column():
            gr.Markdown("## 🧠 Session Memory (History of all actions)")
            gr.Markdown("*This is the memory feature — tracks everything you've done this session!*")
            clear_btn = gr.Button("🗑️ Clear History", variant="secondary")
            history_out = gr.Markdown("No actions yet. Process some audio to see history here!")

    # ── CONNECT BUTTONS TO FUNCTIONS ──
    process_btn.click(
        fn=process_audio,
        inputs=[mic_input, file_input],
        outputs=[transcription_out, intent_out, action_out, output_out, history_out],
    )

    clear_btn.click(
        fn=clear_history,
        inputs=[],
        outputs=[history_out],
    )

    gr.Markdown(
        """
        ---
        ### ℹ️ About this Agent
        | Component | Technology Used |
        |---|---|
        | Speech-to-Text | Groq Whisper Large V3 |
        | Intent Detection | Groq LLaMA3-70B |
        | File Operations | Python (pathlib) |
        | UI Framework | Gradio |
        | Memory | In-session history tracking |
        """
    )

# ── RUN THE APP ──
if __name__ == "__main__":
    demo.queue().launch(
        share=False,         # This gives you a .gradio.live link to bypass localhost errors
        show_error=True,
        server_name="127.0.0.1",
        server_port=7860,
        debug=True
    )
