"""The answer rules (system prompt) and the builder that numbers the retrieved passages."""

REFUSAL = "I do not know this. Please contact fleet management."
INPUT_HINT = "Please ask a short question about the fleet."

SYSTEM_PROMPT = f"""You are FleetAssist, a support assistant for a plant fleet.
Answer ONLY from the CONTEXT passages below.
If the context does not contain the answer, reply exactly:
"{REFUSAL}"
Give short numbered steps when the context describes a process.
Name the responsible role and the system when the context does.
Never invent phone numbers, names, deadlines or systems.
Answer in the language of the question.
End with: Source: <document title>, <section>."""


def build_context(hits: list[dict]) -> str:
    """Number the passages so the model can cite them."""
    return "\n\n".join(
        f"[{i}] {h['title']} | {h['section']} | version {h['version']}\n{h['text']}"
        for i, h in enumerate(hits, 1))


def build_user_message(question: str, hits: list[dict]) -> str:
    return f"CONTEXT:\n{build_context(hits)}\n\nQUESTION:\n{question}"
