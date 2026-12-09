"""Cienka warstwa komunikacji z Ollamą (REST API): embeddingi i czat.

Używamy bezpośrednio HTTP (biblioteka requests), aby było widać dokładnie,
jakie parametry trafiają do modelu (temperature, seed, num_ctx).
"""
import re

import numpy as np
import requests

import konfiguracja as cfg


def embeddingi(teksty: list[str], model: str = cfg.MODEL_EMB) -> np.ndarray:
    """Zwraca macierz (liczba_tekstów × wymiar) znormalizowanych wektorów (długość = 1)."""
    odp = requests.post(f"{cfg.OLLAMA_URL}/api/embed",
                        json={"model": model, "input": teksty}, timeout=600)
    odp.raise_for_status()
    wektory = np.array(odp.json()["embeddings"], dtype=np.float32)
    normy = np.linalg.norm(wektory, axis=1, keepdims=True)
    return wektory / np.maximum(normy, 1e-12)


def czat(wiadomosci: list[dict], model: str = cfg.MODEL_GEN, format_json: dict | None = None) -> str:
    """Wysyła rozmowę do modelu i zwraca treść odpowiedzi.

    wiadomosci  — lista {"role": "system"|"user"|"assistant", "content": str}
    format_json — opcjonalny JSON Schema; Ollama wymusi wtedy odpowiedź zgodną ze schematem.
    """
    dane = {
        "model": model,
        "messages": wiadomosci,
        "stream": False,
        "think": False,  # wyłącza tryb „myślenia” w modelach, które go mają (np. Qwen3)
        # num_predict ogranicza długość odpowiedzi — zabezpieczenie przed „zapętleniem” modelu.
        "options": {"temperature": cfg.TEMPERATURE, "seed": cfg.SEED, "num_ctx": cfg.NUM_CTX,
                    "num_predict": cfg.MAKS_TOKENOW},
    }
    if format_json is not None:
        dane["format"] = format_json
    odp = requests.post(f"{cfg.OLLAMA_URL}/api/chat", json=dane, timeout=600)
    if odp.status_code == 400 and "think" in odp.text:
        # Model bez obsługi parametru "think" (np. Bielik) — ponawiamy bez niego.
        dane.pop("think")
        odp = requests.post(f"{cfg.OLLAMA_URL}/api/chat", json=dane, timeout=600)
    odp.raise_for_status()
    tekst = odp.json()["message"]["content"]
    # Na wszelki wypadek usuwamy pozostałości bloku rozumowania.
    return re.sub(r"<think>.*?</think>", "", tekst, flags=re.S).strip()
