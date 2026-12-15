from pydantic import BaseModel, Field


class PiAuthRequest(BaseModel):
    access_token: str = Field(min_length=1)


class PiAuthResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user_id: str
    pi_uid: str
    username: str | None = None