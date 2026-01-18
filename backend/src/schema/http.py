from pydantic import BaseModel


class InferenceRequest(BaseModel):
  prompt: str


class InferenceResponse(BaseModel):
  output: str
