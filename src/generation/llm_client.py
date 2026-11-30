"""Calls the language model with the key from .env. Never prints or logs the key.

Two providers, chosen in config.yaml (generation.provider):
- gemini:    Google AI Studio key in GEMINI_API_KEY (free quota), REST API
- anthropic: Anthropic key in ANTHROPIC_API_KEY, official SDK
"""
import os
import time

import requests
from dotenv import load_dotenv

from src.utils.helpers import ROOT, load_config

load_dotenv(ROOT / ".env")

KEY_NAMES = {"gemini": "GEMINI_API_KEY", "anthropic": "ANTHROPIC_API_KEY"}
RETRY_STATUS = {429, 500, 502, 503, 504}


class LLMUnavailable(RuntimeError):
    """No key, or the API call failed: the answerer falls back to retrieval-only mode."""


def provider(gen_cfg: dict | None = None) -> str:
    gen_cfg = gen_cfg or load_config()["generation"]
    return gen_cfg.get("provider", "anthropic")


def model_name(gen_cfg: dict | None = None) -> str:
    gen_cfg = gen_cfg or load_config()["generation"]
    return gen_cfg["models"][provider(gen_cfg)]


def _key(gen_cfg: dict | None = None) -> str:
    return os.getenv(KEY_NAMES[provider(gen_cfg)], "").strip()


def has_api_key(gen_cfg: dict | None = None) -> bool:
    return bool(_key(gen_cfg))


def generate(system: str, user: str, gen_cfg: dict) -> str:
    if not has_api_key(gen_cfg):
        raise LLMUnavailable(f"No {KEY_NAMES[provider(gen_cfg)]} in .env - using retrieval-only mode.")
    if provider(gen_cfg) == "gemini":
        return _gemini(system, user, gen_cfg)
    return _anthropic(system, user, gen_cfg)


def _gemini(system: str, user: str, gen_cfg: dict) -> str:
    url = ("https://generativelanguage.googleapis.com/v1beta/models/"
           f"{model_name(gen_cfg)}:generateContent")
    body = {
        "systemInstruction": {"parts": [{"text": system}]},
        "contents": [{"role": "user", "parts": [{"text": user}]}],
        "generationConfig": {"temperature": 0, "maxOutputTokens": gen_cfg.get("max_tokens", 2000)},
    }
    for attempt in range(4):                          # free quota: back off on rate limits
        try:
            r = requests.post(url, json=body, timeout=60,
                              headers={"Content-Type": "application/json",
                                       "x-goog-api-key": _key(gen_cfg)})
        except requests.RequestException as e:
            raise LLMUnavailable("No connection to the Gemini API.") from e
        if r.status_code in RETRY_STATUS and attempt < 3:
            time.sleep(5 * (attempt + 1))
            continue
        if r.status_code in (400, 401, 403):
            raise LLMUnavailable(f"Gemini rejected the request ({r.status_code}); check GEMINI_API_KEY.")
        if not r.ok:
            raise LLMUnavailable(f"The Gemini API returned an error ({r.status_code}).")
        try:
            parts = r.json()["candidates"][0]["content"]["parts"]
        except (KeyError, IndexError, ValueError) as e:
            raise LLMUnavailable("Gemini returned no answer (possibly blocked).") from e
        text = "".join(p.get("text", "") for p in parts).strip()
        if not text:
            raise LLMUnavailable("Gemini returned an empty answer.")
        return text
    raise LLMUnavailable("Gemini rate limit reached; try again in a minute.")


def _anthropic(system: str, user: str, gen_cfg: dict) -> str:
    import anthropic

    client = anthropic.Anthropic(api_key=_key(gen_cfg))
    try:
        # Server-side fallbacks: if the model declines, the API retries on a fallback model.
        response = client.beta.messages.create(
            model=model_name(gen_cfg),
            max_tokens=gen_cfg.get("max_tokens", 2000),
            output_config={"effort": gen_cfg.get("effort", "low")},
            betas=["server-side-fallback-2026-07-01"],
            fallbacks="default",
            system=system,
            messages=[{"role": "user", "content": user}],
        )
    except anthropic.AuthenticationError as e:
        raise LLMUnavailable("The API key in .env was rejected.") from e
    except anthropic.RateLimitError as e:
        raise LLMUnavailable("The API rate limit was reached; try again shortly.") from e
    except anthropic.APIStatusError as e:
        raise LLMUnavailable(f"The API returned an error ({e.status_code}).") from e
    except anthropic.APIConnectionError as e:
        raise LLMUnavailable("No connection to the API.") from e

    if response.stop_reason == "refusal":
        raise LLMUnavailable("The model declined this request.")
    text = "".join(b.text for b in response.content if b.type == "text").strip()
    if not text:
        raise LLMUnavailable("The model returned no text.")
    return text
