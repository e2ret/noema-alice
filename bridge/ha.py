"""Мост к Home Assistant: STT, Assist (conversation) и TTS через REST API HA."""
from __future__ import annotations

import logging
import os

import httpx
import numpy as np

from .audio import ASR_RATE, decode_to_pcm

log = logging.getLogger("ha")

HA_URL = os.environ.get("HA_URL", "http://192.168.1.111:8123").rstrip("/")
HA_TOKEN = os.environ.get("HA_TOKEN", "")
HA_STT = os.environ.get("HA_STT", "stt.vosk")
HA_TTS = os.environ.get("HA_TTS", "tts.piper")
HA_LANG = os.environ.get("HA_LANG", "ru")
HA_AGENT = os.environ.get("HA_AGENT", "")  # пусто — агент по умолчанию (встроенный Assist)
# Локальный ИИ: фразы, начинающиеся с одного из слов HA_LLM_PREFIXES, идут агенту HA_LLM_AGENT.
HA_LLM_AGENT = os.environ.get("HA_LLM_AGENT", "")
HA_LLM_PREFIXES = os.environ.get("HA_LLM_PREFIXES", "ии,нейросеть,спроси ии")

_H = {"Authorization": f"Bearer {HA_TOKEN}"}
_conv: dict[str, str] = {}


def stt_sync(pcm: np.ndarray) -> str:
    raw = (np.clip(pcm, -1, 1) * 32767).astype("<i2").tobytes()
    hdr = f"format=wav; codec=pcm; sample_rate={ASR_RATE}; bit_rate=16; channel=1; language={HA_LANG}"
    r = httpx.post(f"{HA_URL}/api/stt/{HA_STT}", headers={**_H, "X-Speech-Content": hdr}, content=raw, timeout=60)
    r.raise_for_status()
    j = r.json()
    return (j.get("text") or "").strip() if j.get("result") == "success" else ""


def split_llm_prefix(text: str, prefixes: str) -> str | None:
    """Вернуть текст после слова-вызова ИИ или None, если фраза не начинается с него."""
    low = text.strip().lower()
    for p in sorted((x.strip().lower() for x in prefixes.split(",") if x.strip()), key=len, reverse=True):
        if low.startswith(p) and (len(low) == len(p) or low[len(p)] in " ,:;.-"):
            return text.strip()[len(p):].lstrip(" ,:;.-")
    return None


async def converse(device_id: str, text: str) -> str:
    agent = HA_AGENT
    if HA_LLM_AGENT:
        rest = split_llm_prefix(text, HA_LLM_PREFIXES)
        if rest is not None:
            if not rest:
                return "Задайте вопрос после слова ИИ."
            agent, text = HA_LLM_AGENT, rest
    body = {"text": text, "language": HA_LANG}
    if agent:
        body["agent_id"] = agent
    key = f"{device_id}|{agent}"  # у каждого агента свой диалог
    if key in _conv:
        body["conversation_id"] = _conv[key]
    async with httpx.AsyncClient(timeout=90 if agent == HA_LLM_AGENT and agent else 30) as cl:
        r = await cl.post(f"{HA_URL}/api/conversation/process", headers=_H, json=body)
        r.raise_for_status()
        j = r.json()
    if j.get("conversation_id"):
        _conv[key] = j["conversation_id"]
    speech = (((j.get("response") or {}).get("speech") or {}).get("plain") or {}).get("speech") or ""
    log.info("HA: %r -> %r", text, speech)
    return speech


async def tts_pcm(text: str) -> tuple[np.ndarray, int]:
    async with httpx.AsyncClient(timeout=60) as cl:
        r = await cl.post(f"{HA_URL}/api/tts_get_url", headers=_H, json={"engine_id": HA_TTS, "message": text})
        r.raise_for_status()
        j = r.json()
        path = j.get("path") or httpx.URL(j["url"]).raw_path.decode()
        a = await cl.get(HA_URL + path, headers=_H)
        a.raise_for_status()
    import asyncio
    return await asyncio.to_thread(decode_to_pcm, a.content), 48000
