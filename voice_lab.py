"""
voice_lab.py — Генератор примеров голосов для Jarvis
Запуск: python voice_lab.py
Генерит MP3-файлы в папке samples/ — слушай и выбирай.
"""
import asyncio
import sys
from pathlib import Path
import edge_tts


# Каталог голосов для теста (русские + английские)
VOICES = [
    # === Русские ===
    {"name": "Дмитрий",  "id": "ru-RU-DmitryNeural",   "lang": "ru", "vibe": "Серьёзный мужской — классический Джарвис"},
    {"name": "Светлана", "id": "ru-RU-SvetlanaNeural", "lang": "ru", "vibe": "Тёплый женский — дружелюбный ассистент"},

    # === Английские (для англоязычных персонажей / Iron Man вайб) ===
    {"name": "Andrew",   "id": "en-US-AndrewMultilingualNeural", "lang": "en", "vibe": "Глубокий мужской — Iron Man Jarvis"},
    {"name": "Brandon",  "id": "en-US-BrandonMultilingualNeural", "lang": "en", "vibe": "Бархатный мужской — рассказчик"},
    {"name": "Aria",     "id": "en-US-AriaNeural",     "lang": "en", "vibe": "Профессиональный женский — F.R.I.D.A.Y."},
    {"name": "Emma",     "id": "en-US-EmmaMultilingualNeural", "lang": "en", "vibe": "Молодой женский — мультяшный/милый"},
    {"name": "Guy",      "id": "en-US-GuyNeural",      "lang": "en", "vibe": "Энергичный мужской"},
    {"name": "Jenny",    "id": "en-US-JennyNeural",    "lang": "en", "vibe": "Естественный женский"},
    {"name": "Davis",    "id": "en-US-DavisNeural",    "lang": "en", "vibe": "Спокойный мужской — кибер-вайб"},
    {"name": "Tony",     "id": "en-GB-RyanNeural",     "lang": "en", "vibe": "Британский мужской — джентльмен"},
    {"name": "Sonia",    "id": "en-GB-SoniaNeural",    "lang": "en", "vibe": "Британская леди"},
    {"name": "Natasha",  "id": "en-AU-NatashaNeural",  "lang": "en", "vibe": "Австралийский женский"},
]

PHRASE_RU = "Здравствуйте, сэр. Все системы в норме. Я — Джарвис, готов к работе."
PHRASE_EN = "Hello, sir. All systems are operational. I am Jarvis, at your service."

SAMPLES_DIR = Path("samples")


async def generate_voice(voice: dict) -> Path:
    """Сгенерировать MP3 для одного голоса."""
    text = PHRASE_RU if voice["lang"] == "ru" else PHRASE_EN
    safe_name = f"{voice['lang']}_{voice['name']}_{voice['id']}.mp3"
    output_file = SAMPLES_DIR / safe_name

    if output_file.exists():
        return output_file

    communicate = edge_tts.Communicate(text, voice["id"])
    await communicate.save(str(output_file))
    return output_file


async def main():
    SAMPLES_DIR.mkdir(exist_ok=True)

    print("=" * 70)
    print("    JARVIS VOICE LAB  —  генератор голосов для ассистента")
    print("=" * 70)
    print(f"\nВсего голосов: {len(VOICES)}")
    print(f"Сохраняю в:    ./{SAMPLES_DIR}/\n")

    success = 0
    for i, voice in enumerate(VOICES, 1):
        marker = "[РУ]" if voice["lang"] == "ru" else "[EN]"
        line = f"  {i:>2}/{len(VOICES)}  {marker}  {voice['name']:<10}  —  {voice['vibe']}"
        print(line, end=" ", flush=True)
        try:
            filepath = await generate_voice(voice)
            size_kb = filepath.stat().st_size // 1024
            print(f"OK ({size_kb} KB)")
            success += 1
        except Exception as e:
            print(f"FAIL: {e}")

    print()
    print("=" * 70)
    print(f"  ГОТОВО: {success}/{len(VOICES)} файлов в папке samples/")
    print("=" * 70)
    print("\nКак послушать:")
    print("  1. Открой папку samples/ в проводнике")
    print("  2. Двойной клик по любому MP3 — Windows проиграет")
    print("\nИли запусти:  python -c \"import os; os.startfile('samples')\"")


if __name__ == "__main__":
    if sys.platform == "win32":
        asyncio.set_event_loop_policy(asyncio.WindowsSelectorEventLoopPolicy())
    asyncio.run(main())
