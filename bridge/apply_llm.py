import pathlib
root = pathlib.Path("alice_server")
p = root / "app.py"
s = p.read_text(encoding="utf-8")

replacements = [
    (
        'return {"tts": _ha.HA_TTS, "stt": _ha.HA_STT}',
        'return {"tts": _ha.HA_TTS, "stt": _ha.HA_STT, "agent": _ha.HA_AGENT, "llm": _ha.HA_LLM_AGENT, "llm_prefixes": _ha.HA_LLM_PREFIXES}',
    ),
    (
        'return {"tts": _ha.HA_TTS, "stt": _ha.HA_STT, "llm": _ha.HA_LLM_AGENT}',
        'return {"tts": _ha.HA_TTS, "stt": _ha.HA_STT, "agent": _ha.HA_AGENT, "llm": _ha.HA_LLM_AGENT, "llm_prefixes": _ha.HA_LLM_PREFIXES}',
    ),
    (
        'rx = {"tts": r"tts\\.[a-z0-9_]+", "stt": r"stt\\.[a-z0-9_]+"}',
        'rx = {"tts": r"tts\\.[a-z0-9_]+", "stt": r"stt\\.[a-z0-9_]+", "agent": r"(conversation\\.[a-z0-9_]+)?", "llm": r"(conversation\\.[a-z0-9_]+)?", "llm_prefixes": r"[^\\r\\n]{0,200}"}',
    ),
    (
        'rx = {"tts": r"tts\\.[a-z0-9_]+", "stt": r"stt\\.[a-z0-9_]+", "llm": r"(conversation\\.[a-z0-9_]+)?"}',
        'rx = {"tts": r"tts\\.[a-z0-9_]+", "stt": r"stt\\.[a-z0-9_]+", "agent": r"(conversation\\.[a-z0-9_]+)?", "llm": r"(conversation\\.[a-z0-9_]+)?", "llm_prefixes": r"[^\\r\\n]{0,200}"}',
    ),
    (
        'names = {"tts": "HA_TTS", "stt": "HA_STT"}',
        'names = {"tts": "HA_TTS", "stt": "HA_STT", "agent": "HA_AGENT", "llm": "HA_LLM_AGENT", "llm_prefixes": "HA_LLM_PREFIXES"}',
    ),
    (
        'names = {"tts": "HA_TTS", "stt": "HA_STT", "llm": "HA_LLM_AGENT"}',
        'names = {"tts": "HA_TTS", "stt": "HA_STT", "agent": "HA_AGENT", "llm": "HA_LLM_AGENT", "llm_prefixes": "HA_LLM_PREFIXES"}',
    ),
]

for old, new in replacements:
    s = s.replace(old, new)

assert "HA_LLM_PREFIXES" in s, "app.py: не найдены строки /_config (сначала примените apply_config.py)"
p.write_text(s, encoding="utf-8")
print("OK: управление ИИ, основным агентом и триггерами подключено")
