from __future__ import annotations

from typing import Sequence
import math


class DummyEmbeddings:
    """Deterministic lightweight embedding generator for MVP.

    Produces a fixed-size float vector from input text by hashing tokens.
    This is a placeholder until real embedding models are integrated.
    """

    def __init__(self, dim: int = 32):
        self.dim = dim

    def embed_text(self, text: str) -> list[float]:
        if not text:
            return [0.0] * self.dim

        tokens = [t for t in text.lower().split() if t.strip()]
        vec = [0.0] * self.dim
        for i, token in enumerate(tokens):
            h = 0
            for c in token:
                h = (h * 31 + ord(c)) & 0xFFFFFFFF
            idx = h % self.dim
            vec[idx] += (h % 1000) / 1000.0

        # normalize
        norm = math.sqrt(sum(x * x for x in vec))
        if norm > 0:
            vec = [x / norm for x in vec]
        return vec


def embed_batch(texts: Sequence[str], dim: int = 32) -> list[list[float]]:
    e = DummyEmbeddings(dim=dim)
    return [e.embed_text(t) for t in texts]
