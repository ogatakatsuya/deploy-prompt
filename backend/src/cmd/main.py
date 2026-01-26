from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from src.utils.env import env
from src.llm.gemini import create_gemini_client
from src.schema.http import InferenceRequest, InferenceResponse
from src.llm.base import Prompt

app = FastAPI()

# CORS configuration
app.add_middleware(
  CORSMiddleware,
  allow_origins=["*"],
  allow_credentials=True,
  allow_methods=["*"],
  allow_headers=["*"],
)


@app.get("/")
async def health():
  return {"status": "ok"}


@app.post("/inference")
async def inference(req: InferenceRequest) -> InferenceResponse:
  client = create_gemini_client(api_key=env.GEMINI_API_KEY)
  return InferenceResponse(output=await client.generate(Prompt(text=req.prompt)))
