from fastapi import FastAPI
from pydantic import BaseModel

from chat import answer

app = FastAPI()


class AskRequest(BaseModel):
    question: str


class AskResponse(BaseModel):
    answer: str


@app.post("/ask", response_model=AskResponse)
def ask(payload: AskRequest) -> AskResponse:
    return AskResponse(answer=answer(payload.question))
