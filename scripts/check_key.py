"""Check the API key in .env for the provider set in config.yaml, without printing it.

Free: it only asks the provider for the model's details; no text is generated.
Run from the project root:  python scripts/check_key.py
"""
import os
import sys
from pathlib import Path

import requests
from dotenv import load_dotenv

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from src.generation.llm_client import KEY_NAMES, model_name, provider  # noqa: E402
from src.utils.helpers import load_config  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
env = ROOT / ".env"
if not env.exists():
    sys.exit("No .env file. Create it:  Copy-Item .env.example .env   then:  code .env")
load_dotenv(env, override=True)

gen = load_config()["generation"]
prov, model, name = provider(gen), model_name(gen), KEY_NAMES[provider(gen)]
key = os.getenv(name, "").strip()
other = [n for p, n in KEY_NAMES.items() if p != prov and os.getenv(n, "").strip()]

print(f"provider (config.yaml):    {prov}, model {model}")
print(f".env found:                yes ({env})")
print(f"{name + ':':<27}{'present' if key else 'MISSING'}")
if not key:
    if other:
        print(f"  note: a key is saved as {other[0]} instead. Rename that line to {name}=")
    sys.exit(1)
print(f"quotes or spaces inside:   {'YES - remove them' if any(c in key for c in ' \"') else 'no'}")

if prov == "gemini":
    print(f"looks like a Google key:   {'yes' if key.startswith('AIza') or len(key) > 30 else 'NO'}")
    try:
        r = requests.get(f"https://generativelanguage.googleapis.com/v1beta/models/{model}",
                         headers={"x-goog-api-key": key}, timeout=30)
    except requests.RequestException:
        sys.exit("Google says:               could not connect - check the internet connection")
    if r.ok:
        print("Google says:               ACCEPTED - language-model mode will work")
    elif r.status_code == 404:
        sys.exit(f"Google says:               key OK, but model '{model}' was not found - change it in config.yaml")
    else:
        sys.exit(f"Google says:               REJECTED ({r.status_code}) - create a key at aistudio.google.com > Get API key")
else:
    import anthropic
    print(f"starts with sk-ant-:       {'yes' if key.startswith('sk-ant-') else 'NO - not an Anthropic key'}")
    try:
        anthropic.Anthropic(api_key=key).models.retrieve(model)
        print("Anthropic says:            ACCEPTED - language-model mode will work")
    except anthropic.AuthenticationError:
        sys.exit("Anthropic says:            REJECTED (401) - create a key at console.anthropic.com > API Keys")
    except anthropic.APIConnectionError:
        sys.exit("Anthropic says:            could not connect - check the internet connection")
