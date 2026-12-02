from pydantic import BaseModel


class InitPayment(BaseModel):
    user_id: str
    password: str | None = None
    telegram_id: str|None = None
    level: int
    referrer: str | None = None
    type: str | None = None
    university: str | None = None


class MarketerModel(BaseModel):
    telegram_id: str
    username: str
    university: str
    password: str
