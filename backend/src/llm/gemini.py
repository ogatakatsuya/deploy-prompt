import asyncio

from google.genai import Client, types
from langchain_core.prompts.loading import load_prompt_from_config

from .base import LLMClient, Prompt
from src.utils.env import env
from src.prompt.manager import PromptManager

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
    self.prompt_manager = PromptManager()

    if self.api_key is None:
      raise ValueError(
        "API key for Gemini is not set. Please set the 'GEMINI_API_KEY' environment variable."
      )

    self.client = Client(api_key=self.api_key)

  async def generate(self, prompt: Prompt) -> str:
    try:
      prompt_cfg = self.prompt_manager.get_config("english_assistant")
      system_promt = load_prompt_from_config(prompt_cfg).format()
    except Exception as e:
      raise ValueError(f"Failed to load system prompt for Gemini: {e}") from e

    print(f"Using system prompt for Gemini: {system_promt}")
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
