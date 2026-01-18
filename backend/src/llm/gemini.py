import asyncio

from google.genai import Client, types
from langchain_core.prompts import load_prompt

from .base import LLMClient, Prompt
from src.utils.env import env

SYSTEM_PROMPT = """
You are a helpful assistant that speaks in Japanese.
"""


class GeminiTextPrompt:
  def __init__(self, message: str):
    self.message = message

  def to_part(self) -> types.Part:
    return types.Part(text=self.message)


class GeminiPrompt:
  def __init__(
    self,
    messages: list[GeminiTextPrompt],
  ):
    self.messages = messages

  def to_parts(self) -> list[types.Part]:
    return [message.to_part() for message in self.messages]


class GeminiClient(LLMClient):
  def __init__(self, api_key: str, model_name: str = "models/gemini-2.5-flash"):
    self.model_name = model_name
    self.api_key = api_key

    if self.api_key is None:
      raise ValueError(
        "API key for Gemini is not set. Please set the 'GEMINI_API_KEY' environment variable."
      )

    self.client = Client(api_key=self.api_key)

  async def generate(self, prompt: Prompt) -> str:
    try:
      system_promt = await asyncio.to_thread(
        load_prompt, f"{env.PROMPT_DIR}/gemini/base.yaml"
      )
    except Exception:
      raise ValueError("Failed to load system prompt for Gemini.")

    messages = []
    messages.append(GeminiTextPrompt(message=system_promt.format()))
    messages.append(GeminiTextPrompt(message=prompt.text))

    contents = GeminiPrompt(messages=messages)

    response = await self.client.aio.models.generate_content(
      model=self.model_name, contents=types.Content(parts=contents.to_parts())
    )

    if response is None or response.text is None:
      raise ValueError("No response from Gemini API.")

    return response.text


def create_gemini_client(api_key: str) -> LLMClient:
  return GeminiClient(api_key=api_key)
