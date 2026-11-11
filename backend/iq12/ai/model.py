"""Authoritative Azure generation deployment for IQ12.

The GWU resource exposes the GPT-5.4 deployment under this exact identifier.
Embeddings remain configured independently in :mod:`iq12.ai.rag`.
"""

GENERATION_MODEL = "gpt-5.4"


def model_cache_key(value: str) -> str:
    """Namespace persisted/generated artifacts without rewriting old records."""
    return f"{value}|{GENERATION_MODEL}"
