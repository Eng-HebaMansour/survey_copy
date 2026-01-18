import json
import logging

logger = logging.getLogger("Survey Generator API")

def output_schema():
    try:
      with open("./src/llms/schema/survey_full_schema.json") as f:
            logger.info("survey schema | Read schema Successfully")
            return json.load(f)
    # TODO:: check what to return
    except Exception as e:
        logger.error(f"survey schema | Read schema encounter {e}")
        return
