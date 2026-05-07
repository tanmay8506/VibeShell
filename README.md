VibeShell: Autonomous Voice-Guided Software Agent
VibeShell is an agentic coding assistant that bridges the gap between natural language and execution. Built on LangGraph and Llama 3.3 (70B), it doesn't just suggest code—it writes, verifies, and executes it within a sandboxed workspace. By integrating Speech-to-Text (STT) and Text-to-Speech (TTS), VibeCode allows for a hands-free, "vibe-based" development experience where the agent self-corrects its own bugs.

🚀 Key Features
Closed-Loop Execution: The agent follows a strict Write-Read-Execute-Debug cycle. It verifies every file it creates and iterates on the code until the execution output is successful.

Multimodal Interface: Toggle between text and voice modes. Build full-scale scripts using only your microphone.

Stateful Logic: Utilizes a StateGraph to maintain conversation history and tool-call states, ensuring the agent never loses context during complex multi-file tasks.

Shell Integration: Capable of creating directories, installing dependencies, and running Python scripts directly via a controlled run_command tool.

Ultra-Fast Reasoning: Leverages Groq’s Llama-3.3-70B-Versatile model for near-instantaneous decision-making and high-quality code generation.

🛠 Tech Stack
Framework: LangGraph, LangChain

Model: Llama-3.3-70B (via Groq API)

Audio: SpeechRecognition (STT), gTTS (TTS), Pygame (Audio Playback)

Runtime: Python 3.10+

Environment: Windows/Linux Shell

🏗 System Architecture
The project is split into two core modules:

graph.py: Defines the StateGraph. It maps the chatbot node (LLM reasoning) to the tools node (file system/shell access). It uses conditional edges to decide whether to return to the user or fix a runtime error.

main.py: The entry point that handles the UI/UX loop, speech processing, and the streaming of agent events from the graph.

🔧 Installation & Setup
Clone the repository:

Bash
git clone https://github.com/your-username/VibeCode.git
cd VibeCode


2. **Install Dependencies:**
   ```bash
   pip install langgraph langchain_groq speechrecognition gtts pygame python-dotenv
Environment Variables:
Create a .env file in the root directory:

Code snippet
GROQ_API_KEY=your_api_key_here
Run the Agent:

Bash
python main.py

🎮 Usage
Text Mode: Type your instructions (e.g., "Build a weather scraper and save it to workspace/").

Voice Mode: Type voice to switch. Speak your instructions.

Workspace: All generated files are safely contained within the workspace/ folder to prevent system-wide clutter.
