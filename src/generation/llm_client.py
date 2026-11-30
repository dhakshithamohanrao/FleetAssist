"""Calls the Anthropic API with the key from .env. Never prints or logs the key."""
import os

from dotenv import load_dotenv

from src.utils.helpers import ROOT

load_dotenv(ROOT / ".env")


class LLMUnavailable(RuntimeError):
    """No key, or the API call failed: the answerer falls back to retrieval-only mode."""


def has_api_key() -> bool:
    return bool(os.getenv("ANTHROPIC_API_KEY", "").strip())


def generate(system: str, user: str, gen_cfg: dict) -> str:
    if not has_api_key():
        raise LLMUnavailable("No ANTHROPIC_API_KEY in .env - using retrieval-only mode.")
    import anthropic

    client = anthropic.Anthropic()
    try:
        # Server-side fallbacks: if the model declines, the API retries on a fallback model.
        response = client.beta.messages.create(
            model=gen_cfg["model"],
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
