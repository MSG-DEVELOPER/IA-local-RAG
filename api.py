import re

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, field_validator

from chat import answer
from mail import MailDeliveryError, send_commercial_pdf

app = FastAPI()

_EMAIL = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")


class AskRequest(BaseModel):
    question: str


class AskResponse(BaseModel):
    answer: str


@app.post("/ask", response_model=AskResponse)
def ask(payload: AskRequest) -> AskResponse:
    return AskResponse(answer=answer(payload.question))


class SendPdfRequest(BaseModel):
    email: str

    @field_validator("email")
    @classmethod
    def valid_email(cls, value: str) -> str:
        value = value.strip()
        if not _EMAIL.fullmatch(value):
            raise ValueError("dirección de email no válida")
        return value


class SendPdfResponse(BaseModel):
    ok: bool


@app.post("/send-pdf", response_model=SendPdfResponse)
def send_pdf(payload: SendPdfRequest) -> SendPdfResponse:
    try:
        send_commercial_pdf(payload.email)
    except MailDeliveryError as exc:
        raise HTTPException(status_code=503, detail=str(exc)) from None
    return SendPdfResponse(ok=True)
