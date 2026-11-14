import pathlib
root = pathlib.Path("alice_server")
p = root / "app.py"
s = p.read_text(encoding="utf-8")
if "HA_LLM_AGENT" not in s:
    for old, new in [
        ('return {"tts": _ha.HA_TTS, "stt": _ha.HA_STT}', 'return {"tts": _ha.HA_TTS, "stt": _ha.HA_STT, "llm": _ha.HA_LLM_AGENT}'),
        ('rx = {"tts": r"tts\\.[a-z0-9_]+", "stt": r"stt\\.[a-z0-9_]+"}',
         'rx = {"tts": r"tts\\.[a-z0-9_]+", "stt": r"stt\\.[a-z0-9_]+", "llm": r"(conversation\\.[a-z0-9_]+)?"}'),
        ('names = {"tts": "HA_TTS", "stt": "HA_STT"}', 'names = {"tts": "HA_TTS", "stt": "HA_STT", "llm": "HA_LLM_AGENT"}'),
    ]:
        assert old in s, f"app.py: не найдено (сначала apply_config.py): {old[:60]}"
        s = s.replace(old, new)
    p.write_text(s, encoding="utf-8")
print("OK: локальный ИИ подключён (скопируйте и новый ha.py: apply_ha.py)")
