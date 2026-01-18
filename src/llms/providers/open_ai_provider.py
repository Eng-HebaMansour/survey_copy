import time
from src.config.config import base_config
import logging
from langchain_openai import ChatOpenAI
from langchain_openai.middleware import OpenAIModerationMiddleware
from src.llms.schema.read_schema import output_schema
from openai import OpenAI



logger = logging.getLogger("Survey Generator API")

logger.info("openai_provider| Loading OpenAIProvider module")


class OpenAIProvider:
    """OpenAI API provider for GPT models using official OpenAI client."""

    def __init__(self):
        logger.info("openai_provider | Initializing OpenAIProvider")

        self.model_name = base_config["OpenAIProvider"].get('model_name')
        self.temperature = base_config["OpenAIProvider"].get('temperature')
        self.max_tokens = base_config["OpenAIProvider"].get('max_tokens')
        self.max_input_chars = base_config["OpenAIProvider"].get('max_input_chars')
        self.api_key = base_config["OpenAIProvider"].get("api_key")
        logger.info(f"openai_provider | Model_feature: name:{self.model_name},"
                    f"Temperature: {self.temperature}, Max tokens: {self.max_tokens},"
                    f"Max input chars: {self.max_input_chars}, API key loaded: {bool(self.api_key)}")

    def set_client(self):
        try:
            self.client = ChatOpenAI(
                model=self.model_name,
                api_key=self.api_key,
                temperature=0,
                timeout=90
            ).with_structured_output(method="json_schema", schema=output_schema(), include_raw=True, strict=True)
            logger.info("openai_provider | ChatOpenAI client initialized successfully")
            return self.client

        except Exception as e:
            logger.error(f"openai_provider | ERROR initializing ChatOpenAI client: {str(e)}")
            raise e


    def get_model_name(self) -> str:
        """Return the model name."""
        logger.info("openai_provider | [CALL] get_model_name()")
        return self.model_name

class Moderator(OpenAIProvider):
    def __init__(self):
        super().__init__()
        self.moderation_config =  base_config["OpenAIModeration"]
        self.model_name= base_config["OpenAIModeration"]["model"]

    def set_client(self):
        self.moderation_client = OpenAI(api_key=self.api_key).moderations
        return self.moderation_client

    def moderate(self, message:str):
        r = self.set_client().create(model=self.model_name, input=message)
        result = r.results[0]
        is_flagged = result.flagged
        if is_flagged:
            categories = result.categories.model_dump()
            violation_categories = [cat for cat, flagged in categories.items() if flagged]
            scores = result.category_scores.model_dump()
            return {"flagged": is_flagged,
                    "moderation_result": {
                "categories": categories,
                "category_scores": scores,
                "violation_categories": f'{base_config["OpenAIModeration"]["violation_message"]}:{violation_categories}'
            }}
        else:
          return {"flagged": is_flagged,
                  "moderation_result": {
              "categories": result.categories.model_dump(),
              "category_scores": result.category_scores.model_dump(),
              "violation_categories":None
          }}
