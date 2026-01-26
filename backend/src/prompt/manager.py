from copy import deepcopy
import time
from typing import Optional
import yaml
import requests

from src.utils.env import env


class PromptManager:
  def __init__(self):
    # AppConfig settings from environment variables
    self.appconfig_host = env.APPCONFIG_HOST
    self.appconfig_application = env.APPCONFIG_APPLICATION
    self.appconfig_environment = env.APPCONFIG_ENVIRONMENT
    self.appconfig_profile = env.APPCONFIG_PROFILE

    # Cache settings
    self.cache_ttl = env.APPCONFIG_CACHE_TTL  # seconds
    self._cache: Optional[dict] = None
    self._cache_time: float = 0

  def _fetch_from_appconfig(self) -> dict:
    """Fetch configuration from AppConfig Agent"""
    url = (
      f"http://{self.appconfig_host}/applications/{self.appconfig_application}"
      f"/environments/{self.appconfig_environment}"
      f"/configurations/{self.appconfig_profile}"
    )

    try:
      response = requests.get(url, timeout=3)
      response.raise_for_status()
      return yaml.safe_load(response.text)
    except Exception as e:
      # If cache exists, use it as failsafe
      if self._cache is not None:
        print(f"Warning: Failed to fetch from AppConfig, using cache: {e}")
        return self._cache
      raise RuntimeError(f"Failed to fetch configuration from AppConfig: {e}")

  def _get_all_prompts(self) -> dict:
    """Get all prompts configuration with caching"""
    current_time = time.time()

    # Return cache if still valid
    if self._cache is not None and (current_time - self._cache_time) < self.cache_ttl:
      return self._cache

    # Fetch new configuration
    data = self._fetch_from_appconfig()

    # Update cache
    self._cache = data
    self._cache_time = current_time

    return data

  def get_config(self, prompt_name: str) -> dict:
    """Get specific prompt configuration by name"""
    data = self._get_all_prompts()

    try:
      cfg = data["prompts"][prompt_name]
    except KeyError:
      raise ValueError(f"Prompt configuration '{prompt_name}' not found.")

    return deepcopy(cfg)
