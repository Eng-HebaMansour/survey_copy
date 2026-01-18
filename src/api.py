
from src.utils.middleware import IPBlockMiddleware, PasswordAuthMiddleware
from fastapi import FastAPI, HTTPException, Request, APIRouter, status
from src.llms.workflow.generator_flow import GeneralSurvey
from src.utils.schema import Survey
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from dotenv import load_dotenv
import uuid
import logging


load_dotenv()

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | app | %(message)s"
)
logger = logging.getLogger("Survey Generator API")
logger.info("app | Starting API service...")

survey = GeneralSurvey()
survey.graph_build()
logger.info("API | GeneralSurveyGraph initialized.")

survey_router = APIRouter(
    prefix="/survey_ai/v1",
    tags=["survey_ai"]
)
app = FastAPI(title="Gen-Survey Template API")

@survey_router.get("/health_check")
def health_check():
    logger.info("api app | health_check endpoint called.")
    return JSONResponse(
        status_code=200,
        content="am a live"
    )


@survey_router.post("/general")
def general_survey(request: Survey):
    logger.info("api app| general endpoint called.")

    try:
        thread_id = request.thread_id if request.thread_id else str(uuid.uuid4())
        logger.info(f"api app| Using thread_id: {thread_id}")
        logger.info("api app | Invoking General Survey ...")
        response = survey.invoke(
            request.model_dump(),
            config={"configurable": {"thread_id": thread_id}}
        )

        logger.info("api app | Graph invocation successful.")

        return JSONResponse(
            status_code=200,
            content={"thread_id": thread_id,
                     "data": response["output"]}
        )

    except Exception as e:
        logger.exception(f"api app | ERROR in general_survey: {str(e)}")
        return JSONResponse(
            status_code=500,
            content={"error": "Internal server error"}
        )

app.add_middleware(IPBlockMiddleware)
app.add_middleware(PasswordAuthMiddleware)
app.add_middleware(
    CORSMiddleware,
    allow_credentials=True,
    allow_methods=["GET", "POST"],
    allow_headers=["*"],
)

app.include_router(survey_router)