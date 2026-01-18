import os
from dotenv import load_dotenv
import os, logging

logger = logging.getLogger("Survey Generator API")
logger.info("config | Starting configuration loading sequence")

load_dotenv()

OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
API_AUTH_PASSWORD = os.getenv("API_AUTH_PASSWORD")

logger.info(f"config | OPENAI KEY LOADED: {bool(OPENAI_API_KEY)}")
logger.info(f"config | API PASSWORD LOADED: {bool(API_AUTH_PASSWORD)}")

ENV = os.getenv("APP_ENV", "qa")
logger.info(f"config | Application environment detected: {ENV}")

base_config = {
    "OpenAIProvider": {
        "model_name": "gpt-4.1",
        "temperature":0.7,
        "max_tokens": 1500,
        "max_input_chars": 10240,
        "api_key": OPENAI_API_KEY,
    },
    "OpenAIModeration":{
            "model": "omni-moderation-latest",
            "check_input": True,
            "check_output": False,
             "check_tool_results": False,
             "exit_behavior": "error",
              "violation_message":""
    }
}
url = {"BASE_URL":"https://admin.kayanhr.com/"}

