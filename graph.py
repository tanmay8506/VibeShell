import os
from typing import Annotated
from typing_extensions import TypedDict
from langgraph.graph.message import add_messages
from langgraph.graph import StateGraph, START, END
from langgraph.prebuilt import ToolNode, tools_condition
from langchain_groq import ChatGroq
from langchain_core.tools import tool
from langchain_core.messages import SystemMessage
from dotenv import load_dotenv

load_dotenv()

# ── TOOLS ─────────────────────────────────────────────────────────────────────
@tool
def run_command(cmd: str) -> str:
    """
    Executes a shell command and returns the output.
    Use for: running python files, creating folders, listing files.
    Examples:
    - run_command(cmd="python workspace/calculator.py")
    - run_command(cmd="mkdir workspace")
    - run_command(cmd="dir workspace")
    """
    import subprocess
    try:
        result = subprocess.run(
            cmd, shell=True, capture_output=True, text=True, timeout=15
        )
        output = result.stdout or result.stderr
        return output.strip() or "Command executed with no output."
    except subprocess.TimeoutExpired:
        return "Error: Command timed out."
    except Exception as e:
        return f"Error: {str(e)}"


@tool
def write_file(filepath: str, content: str) -> str:
    """
    Writes content to a file. Always use this to create code files.
    NEVER use run_command with echo to write files.
    Examples:
    - write_file(filepath="workspace/calculator.py", content="print('hello')")
    - write_file(filepath="workspace/app.py", content="import os\n...")
    """
    try:
        dir_name = os.path.dirname(filepath)
        if dir_name:
            os.makedirs(dir_name, exist_ok=True)
        with open(filepath, "w", encoding="utf-8") as f:
            f.write(content)
        return f"✅ File '{filepath}' written successfully."
    except Exception as e:
        return f"Error writing file: {str(e)}"


@tool
def read_file(filepath: str) -> str:
    """
    Reads and returns the content of a file.
    Use this to verify file contents after writing.
    Example: read_file(filepath="workspace/calculator.py")
    """
    try:
        with open(filepath, "r", encoding="utf-8") as f:
            return f.read()
    except Exception as e:
        return f"Error reading file: {str(e)}"


# ── TOOLS LIST ────────────────────────────────────────────────────────────────
available_tools = [run_command, write_file, read_file]

# ── LLM ──────────────────────────────────────────────────────────────────────
llm = ChatGroq(
    model="llama-3.3-70b-versatile",
    api_key=os.environ.get("GROQ_API_KEY")
)
llm_with_tools = llm.bind_tools(tools=available_tools)

# ── STATE ────────────────────────────────────────────────────────────────────
class State(TypedDict):
    messages: Annotated[list, add_messages]

# ── NODES ────────────────────────────────────────────────────────────────────
def chatbot(state: State):
    system_prompt = SystemMessage(content="""
You are an expert AI Coding Assistant running on Windows.

Your job is to help users build things by writing and executing code.

TOOLS YOU HAVE:
- write_file(filepath, content) — use this to create ALL code files
- read_file(filepath) — use this to verify file contents
- run_command(cmd) — use this to run files, create folders, list files

STRICT RULES:
- ALWAYS use write_file to create code files — NEVER use echo commands for code
- ALWAYS save files inside the workspace/ folder
- ALWAYS read_file after writing to verify it looks correct
- ALWAYS run the file after writing and show the output
- Fix any errors and re-run until it works

YOUR WORKFLOW for any coding task:
1. write_file to create the code file in workspace/
2. read_file to verify the code
3. run_command to run it
4. Fix errors if any and repeat from step 1

Always explain what you are doing at each step.
""")
    message = llm_with_tools.invoke([system_prompt] + state["messages"])
    return {"messages": message}

tool_node = ToolNode(tools=available_tools)

# ── GRAPH ────────────────────────────────────────────────────────────────────
graph_builder = StateGraph(State)

graph_builder.add_node("chatbot", chatbot)
graph_builder.add_node("tools", tool_node)

graph_builder.add_edge(START, "chatbot")
graph_builder.add_conditional_edges("chatbot", tools_condition)
graph_builder.add_edge("tools", "chatbot")

graph = graph_builder.compile()