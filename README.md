# J.A.R.V.I.S — Voice Desktop Assistant

Персональный голосовой ассистент для Windows на базе Claude API в стиле Iron Man.

![Status](https://img.shields.io/badge/status-MVP-blue) ![Python](https://img.shields.io/badge/python-3.10%2B-green)

## Что внутри

- **`jarvis_demo.py`** — десктопное приложение с Iron Man UI, голосовым ответом и чатом с Claude
- **`voice_lab.py`** — генератор сэмплов 10+ голосов (Edge-TTS, бесплатно) для выбора голоса ассистента
- Темная тема с пульсирующим ядром (как у Тони Старка)
- Без облака — всё работает локально, кроме вызовов к Claude API

## Скриншоты

Запуск:

```
J.A.R.V.I.S — Iron Man Edition
   ┌──────────────┐  ┌────────────────────────┐
   │      ◉       │  │ ◆ JARVIS               │
   │   ⊙ CORE ⊙   │  │ Системы запущены, сэр. │
   │              │  │ Чем могу быть полезен? │
   │   STANDBY    │  │                        │
   └──────────────┘  │ [Введите команду...]   │
                     └────────────────────────┘
```

## Установка

### 1. Зависимости

```powershell
pip install -r requirements.txt
```

> **PyAudio** (для микрофона) ставится отдельно. На Windows:
> ```
> pip install pipwin
> pipwin install pyaudio
> ```

### 2. API ключ Anthropic

1. Получи ключ на [console.anthropic.com](https://console.anthropic.com/settings/keys)
2. Скопируй `.env.example` → `.env` и подставь ключ:
   ```
   ANTHROPIC_API_KEY=sk-ant-api03-...
   ```
3. Или установи как переменную окружения:
   ```powershell
   $env:ANTHROPIC_API_KEY="sk-ant-..."
   ```

Без ключа Джарвис работает в **DEMO MODE** (озвучка работает, ответы — заготовленные).

## Запуск

### Главное приложение

```powershell
python jarvis_demo.py
```

### Прослушать примеры голосов

```powershell
python voice_lab.py
```

Создаст папку `samples/` с MP3-файлами для каждого голоса. Двойной клик в проводнике — слушаешь.

## Доступные голоса

| Язык | Голос | Вайб |
|------|-------|------|
| RU | Дмитрий | Серьёзный мужской — классический Джарвис |
| RU | Светлана | Тёплый женский — дружелюбный ассистент |
| EN | Andrew | Глубокий мужской — Iron Man Jarvis |
| EN | Aria | Профессиональный женский — F.R.I.D.A.Y. |
| EN | Emma | Молодой женский — мультяшный/милый |
| EN | Tony (Ryan) | Британский джентльмен |
| EN | Sonia | Британская леди |
| EN | Natasha | Австралийский женский |

## Roadmap

- [x] MVP с Iron Man темой и голосом
- [x] Демо-режим без API ключа
- [x] Подключение Claude Opus 4.7
- [ ] Голосовой ввод (микрофон)
- [ ] Wake word ("Эй, Джарвис...")
- [ ] Системные команды (открой программу, поиск файлов)
- [ ] Дополнительные темы: Cyberpunk, Anime, Hacker, Minimal, Retro
- [ ] Overlay-режим (прозрачное окно поверх рабочего стола)
- [ ] Виджеты: часы, погода, CPU/RAM, заметки
- [ ] Pro-версия с клонированием голоса (ElevenLabs)

## Стек

- **Python 3.10+**
- **CustomTkinter** — современный GUI
- **Edge-TTS** — синтез речи Microsoft Edge (бесплатно, нейросетевой)
- **pygame** — воспроизведение MP3
- **anthropic** — Claude API SDK
- **Claude Opus 4.7** — модель

## Лицензия

MIT
