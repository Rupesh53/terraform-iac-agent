import os
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent
MODULES_DIR = Path(os.getenv("TERRAFORM_MODULES_DIR", str(PROJECT_ROOT / "modules"))).expanduser()
GENERATED_DIR = Path(os.getenv("GENERATED_DIR", str(PROJECT_ROOT / "terraform-agent-generated"))).expanduser()

OLLAMA_BASE_URL = os.getenv("OLLAMA_BASE_URL", "http://localhost:11434").rstrip("/")
OLLAMA_MODEL = os.getenv("OLLAMA_MODEL", "llama3.1")
# Keep a generous timeout for CPU inference; reduce output size to improve latency.
OLLAMA_TIMEOUT_SECONDS = int(os.getenv("OLLAMA_TIMEOUT_SECONDS", "240"))
OLLAMA_NUM_CTX = int(os.getenv("OLLAMA_NUM_CTX", "4096"))
OLLAMA_NUM_PREDICT = int(os.getenv("OLLAMA_NUM_PREDICT", "2200"))
MODULE_SOURCE = os.getenv("MODULE_SOURCE", "").strip()
GITHUB_BASE_BRANCH = os.getenv("GITHUB_BASE_BRANCH", "master")
