from typing import List, Optional, TypedDict
from enum import Enum
import yaml
import logging


logger = logging.getLogger("Survey Generator API")

# Read Prompts file
with open("./src/llms/helpers/prompts.yml", "r", encoding="utf-8") as f:
    prompts = yaml.safe_load(f)
    logger.info("prompt_helpers| prompts.yaml loaded successfully")

# READ FROM OPENAI GROUP
OPENAI_PROMPTS = prompts.get("OPENAI")
logger.info(f"prompt_helpers | OPENAI prompt group loaded: {bool(OPENAI_PROMPTS)}")

class OpenAILLMPrompts(Enum):
    MAIN_PROMPT = OPENAI_PROMPTS.get("MAIN_PROMPT"),
    REGENERATE = OPENAI_PROMPTS.get("Regenerate_Prompt"),