from typing import List, Optional
from pydantic import BaseModel
from typing_extensions import Literal


class GeneralSurvey(BaseModel):
    description: str
    num_questions: Optional[int] = None
    focus_area: List[str]

class Survey(BaseModel):
    function: Literal["generate", "regenerate"]
    thread_id: str
    data: Optional[GeneralSurvey] = None
    feedback: Optional[str] = None