from pathlib import Path
 
 
BASE_DIR = Path(__file__).resolve().parent
WORKSPACE_DIR = (BASE_DIR / "workspace").resolve()
 
#MODEL_NAME = "gemma4:latest"
#MODEL_NAME = "Qwen2.5-coder"
#MODEL_NAME = "qwen2.5-agent"
MODEL_NAME = "qwen2.5-agent-32k"

NUM_CTX = 32256

MAX_ITERATIONS = 20

OLLAMA_OPTIONS = {
    "num_ctx": 32768,
    "num_predict": 4096,
    "temperature": 0.2
}



MAX_FILE_SIZE = 200_000
COMMAND_TIMEOUT = 90
 
ALLOWED_COMMANDS = {
"python",
"py",
"pytest",
}
