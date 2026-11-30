"""Check the Anthropic API key in .env without printing it. Free: no text is generated.

Run from the project root:  python scripts/check_key.py
"""
import os
import sys
from pathlib import Path

import anthropic
from dotenv import load_dotenv

ROOT = Path(__file__).resolve().parents[1]
env = ROOT / ".env"
if not env.exists():
    sys.exit("No .env file. Create it:  Copy-Item .env.example .env   then:  code .env")
load_dotenv(env, override=True)
key = os.getenv("ANTHROPIC_API_KEY", "").strip()

print(f".env found:                yes ({env})")
print(f"key present:               {'yes' if key else 'NO - the line is ANTHROPIC_API_KEY= with nothing after it'}")
if not key:
    sys.exit(1)
print(f"starts with sk-ant-:       {'yes' if key.startswith('sk-ant-') else 'NO - not an Anthropic key, or copied wrongly'}")
print(f"length:                    {len(key)} characters (a full Anthropic key is about 100)")
print(f"quotes or spaces inside:   {'YES - remove them' if any(c in key for c in ' \"') else 'no'}")

try:
    anthropic.Anthropic(api_key=key).models.retrieve("claude-opus-5-5")
    print("Anthropic says:            ACCEPTED - language-model mode will work")
except anthropic.AuthenticationError:
    sys.exit("Anthropic says:            REJECTED (401 invalid key) - create a new key at "
             "console.anthropic.com > API Keys and copy the full key from the pop-up")
except anthropic.PermissionDeniedError:
    sys.exit("Anthropic says:            key valid, but no access to this model (check Billing / credits)")
except anthropic.APIConnectionError:
    sys.exit("Anthropic says:            could not connect - check the internet connection")
