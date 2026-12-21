from pydantic import BaseModel, Field


class RegisterIn(BaseModel):
    username: str
    password: str


class LoginIn(BaseModel):
    username: str
    password: str


class TokenOut(BaseModel):
    token: str
    username: str


class UserOut(BaseModel):
    id: int
    username: str
    mode: str
    learning_goal: str


class MeUpdate(BaseModel):
    mode: str = Field(default="sim", max_length=10)
    learning_goal: str = Field(default="", max_length=200)


class RecordIn(BaseModel):
    symbol: str = Field(min_length=1, max_length=10)
    name: str = Field(default="", max_length=50)
    mode: str = Field(default="sim", max_length=10)
    decision_date: str = Field(min_length=1, max_length=10)
    thesis: str = Field(default="", max_length=1000)
    action: str = Field(default="", max_length=1000)
    stage: str = Field(default="", max_length=20)
    reason: str = Field(default="", max_length=20)
    emotion: str = Field(default="", max_length=20)
    lesson: str = Field(default="", max_length=1000)


class ChecklistIn(BaseModel):
    text: str = Field(min_length=1, max_length=200)


class MarketAnalysisIn(BaseModel):
    symbol: str = Field(min_length=1, max_length=12)
    days: int = Field(default=365, ge=60, le=3650)

