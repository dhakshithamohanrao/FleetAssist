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
The context is in German. ALWAYS answer in the language of the QUESTION: if the question is
English, translate the steps into English, but keep system names, button labels, form codes and
numbers exactly as written in the context (for example FleetBook, "Neue Buchung", KS-NNNN).
End with: Source: <document title>, <section>."""


def build_context(hits: list[dict]) -> str:
    """Number the passages so the model can cite them."""
    return "\n\n".join(
        f"[{i}] {h['title']} | {h['section']} | version {h['version']}\n{h['text']}"
        for i, h in enumerate(hits, 1))


_GERMAN_HINTS = ("ä", "ö", "ü", "ß", " ich ", " wie ", " was ", " der ", " die ", " das ",
                 " ist ", " mit ", " und ", " nicht ", " wann ", " wo ", " kann ", " muss ",
                 "schluessel", "kasten", "fahrzeug", "buchung", "beleg", "schaden", "hochzeit",
                 "fuehrerschein", "klemmt", "abholen", "rückgabe", "rueckgabe")


def question_language(question: str) -> str:
    """German or English, from a few common German words and letters (good enough for 2 languages)."""
    q = f" {question.lower()} "
    return "German" if any(h in q for h in _GERMAN_HINTS) else "English"


def build_user_message(question: str, hits: list[dict]) -> str:
    # The passages are German; small models tend to copy their language, so say it explicitly.
    lang = question_language(question)
    return (f"CONTEXT:\n{build_context(hits)}\n\nQUESTION:\n{question}\n\n"
            f"Write the whole answer in {lang}, translating from the context if needed. "
            f"Keep the source line's document title and section exactly as written in the context.")
