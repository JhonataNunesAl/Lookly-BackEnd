from langchain.chat_models import init_chat_model
from pathlib import Path
from core.config import 



SYSTEM_PROMPT = (
    Path(__file__).resolve().parent
    / "system_prompt_agent.md"
).read_text(encoding="utf-8")


model = init_chat_model()


