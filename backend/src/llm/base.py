from abc import ABCMeta, abstractmethod


class Prompt:
  def __init__(self, text: str):
    self.text = text


class LLMClient(metaclass=ABCMeta):
  @abstractmethod
  async def generate(self, prompt: Prompt) -> str:
    raise NotImplementedError("Subclasses must implement the generate method.")
