"""
jarvis_demo.py — JARVIS Desktop Assistant (демо)
Запуск: python jarvis_demo.py

Что умеет:
  - Тёмный Iron Man UI с анимированным ядром
  - Чат с Claude (если задан ANTHROPIC_API_KEY) или эхо-режим
  - Озвучка ответа голосом Дмитрия (Edge-TTS)
"""
import asyncio
import os
import random
import threading
import tempfile
from pathlib import Path

import customtkinter as ctk
import edge_tts
import pygame

try:
    from anthropic import Anthropic
    HAS_ANTHROPIC = True
except ImportError:
    HAS_ANTHROPIC = False


# === Конфигурация ===
VOICE_ID = "ru-RU-DmitryNeural"   # Голос Джарвиса
MODEL = "claude-opus-4-7"
JARVIS_SYSTEM = (
    "Ты Джарвис — персональный ИИ-ассистент в стиле Тони Старка. "
    "Отвечай кратко (1-3 предложения), профессионально, с лёгкой иронией. "
    "Обращайся к пользователю «сэр» или «босс». На русском. "
    "Без markdown, без списков — твои ответы будут озвучены."
)

FALLBACK_REPLIES = [
    "Принято к сведению, сэр. Хотя для полноценного диалога мне нужен API-ключ Anthropic.",
    "Понял. Без подключения к нейросети могу только подтверждать получение команд.",
    "Услышал, босс. Передайте API-ключ через переменную ANTHROPIC_API_KEY и я заговорю осмысленно.",
    "Команда зафиксирована. Активирую демо-режим — голос работает, мозги ждут ключа.",
]

# Цвета темы Iron Man
COLOR_BG = "#0a0e1a"
COLOR_PANEL = "#0f1626"
COLOR_ACCENT = "#00d9ff"
COLOR_ACCENT_DARK = "#0099cc"
COLOR_TEXT = "#e0f4ff"
COLOR_DIM = "#5a7090"


# === Воспроизведение голоса ===
class VoiceEngine:
    def __init__(self, voice_id=VOICE_ID):
        self.voice_id = voice_id
        pygame.mixer.init()
        self._lock = threading.Lock()

    def speak(self, text, on_start=None, on_end=None):
        """Синтезирует и проигрывает текст. Блокирует до окончания."""
        with self._lock:
            try:
                if on_start:
                    on_start()
                tmp = Path(tempfile.gettempdir()) / "jarvis_speech.mp3"
                asyncio.run(self._gen(text, tmp))
                pygame.mixer.music.load(str(tmp))
                pygame.mixer.music.play()
                while pygame.mixer.music.get_busy():
                    pygame.time.wait(50)
                pygame.mixer.music.unload()
            except Exception as e:
                print(f"[Voice error] {e}")
            finally:
                if on_end:
                    on_end()

    async def _gen(self, text, output: Path):
        communicate = edge_tts.Communicate(text, self.voice_id)
        await communicate.save(str(output))


# === GUI ===
class JarvisDemo:
    def __init__(self):
        ctk.set_appearance_mode("dark")
        ctk.set_default_color_theme("blue")

        self.root = ctk.CTk()
        self.root.title("J.A.R.V.I.S — Iron Man Edition")
        self.root.geometry("900x650")
        self.root.configure(fg_color=COLOR_BG)

        self.voice = VoiceEngine()
        self.chat_history = []
        self.is_speaking = False
        self.pulse_size = 100

        # Claude client
        api_key = os.getenv("ANTHROPIC_API_KEY", "")
        self.client = None
        if HAS_ANTHROPIC and api_key:
            try:
                self.client = Anthropic(api_key=api_key)
            except Exception as e:
                print(f"[Anthropic init] {e}")

        self._build_ui()
        self._greet()

    # ---------- UI ----------
    def _build_ui(self):
        # Header
        header = ctk.CTkFrame(self.root, fg_color=COLOR_PANEL, corner_radius=0, height=60)
        header.pack(fill="x")
        header.pack_propagate(False)

        ctk.CTkLabel(
            header,
            text="◢ J.A.R.V.I.S ◣",
            font=ctk.CTkFont(family="Consolas", size=22, weight="bold"),
            text_color=COLOR_ACCENT,
        ).pack(side="left", padx=24, pady=12)

        status_text = "● ONLINE — Claude API" if self.client else "● DEMO MODE — нет API ключа"
        status_color = COLOR_ACCENT if self.client else "#ff8800"
        self.status_label = ctk.CTkLabel(
            header, text=status_text,
            font=ctk.CTkFont(family="Consolas", size=12),
            text_color=status_color,
        )
        self.status_label.pack(side="right", padx=24)

        # Main body — слева ядро, справа чат
        body = ctk.CTkFrame(self.root, fg_color=COLOR_BG, corner_radius=0)
        body.pack(fill="both", expand=True)

        # === Левая часть: пульсирующее ядро ===
        core_panel = ctk.CTkFrame(body, fg_color=COLOR_BG, width=320)
        core_panel.pack(side="left", fill="y", padx=20, pady=20)
        core_panel.pack_propagate(False)

        self.core_canvas = ctk.CTkCanvas(
            core_panel, width=280, height=280,
            bg=COLOR_BG, highlightthickness=0,
        )
        self.core_canvas.pack(pady=20)
        self._draw_core()

        self.core_status = ctk.CTkLabel(
            core_panel, text="STANDBY",
            font=ctk.CTkFont(family="Consolas", size=14, weight="bold"),
            text_color=COLOR_DIM,
        )
        self.core_status.pack(pady=10)

        # === Правая часть: чат ===
        chat_panel = ctk.CTkFrame(body, fg_color=COLOR_PANEL, corner_radius=12)
        chat_panel.pack(side="right", fill="both", expand=True, padx=(0, 20), pady=20)

        ctk.CTkLabel(
            chat_panel, text="// CONVERSATION LOG",
            font=ctk.CTkFont(family="Consolas", size=12, weight="bold"),
            text_color=COLOR_DIM,
        ).pack(anchor="w", padx=20, pady=(15, 5))

        self.chat_frame = ctk.CTkScrollableFrame(
            chat_panel, fg_color=COLOR_BG, corner_radius=8,
        )
        self.chat_frame.pack(fill="both", expand=True, padx=15, pady=10)

        # Поле ввода
        input_panel = ctk.CTkFrame(chat_panel, fg_color="transparent")
        input_panel.pack(fill="x", padx=15, pady=(0, 15))

        self.input_field = ctk.CTkEntry(
            input_panel,
            placeholder_text="Введите команду, сэр...",
            font=ctk.CTkFont(size=14), height=42,
            fg_color=COLOR_BG, border_color=COLOR_ACCENT_DARK,
            text_color=COLOR_TEXT, border_width=2,
        )
        self.input_field.pack(side="left", fill="x", expand=True, padx=(0, 10))
        self.input_field.bind("<Return>", lambda _: self._on_send())

        self.send_button = ctk.CTkButton(
            input_panel, text="ОТПРАВИТЬ",
            font=ctk.CTkFont(family="Consolas", size=13, weight="bold"),
            width=140, height=42,
            fg_color=COLOR_ACCENT, hover_color=COLOR_ACCENT_DARK,
            text_color="#000000",
            command=self._on_send,
        )
        self.send_button.pack(side="right")

        self.input_field.focus()

    def _draw_core(self):
        """Рисует пульсирующее ядро (как у Тони Старка)."""
        self.core_canvas.delete("all")
        cx, cy = 140, 140
        size = self.pulse_size

        # Внешние кольца
        for i, alpha in enumerate([0.15, 0.3, 0.5]):
            r = size + 30 + i * 15
            self.core_canvas.create_oval(
                cx - r, cy - r, cx + r, cy + r,
                outline=COLOR_ACCENT_DARK, width=1,
            )

        # Ядро
        self.core_canvas.create_oval(
            cx - size, cy - size, cx + size, cy + size,
            fill=COLOR_ACCENT_DARK, outline=COLOR_ACCENT, width=3,
        )
        # Внутренний свет
        for i, r in enumerate([size - 20, size - 40, size - 60]):
            if r > 0:
                self.core_canvas.create_oval(
                    cx - r, cy - r, cx + r, cy + r,
                    fill=COLOR_ACCENT, outline="",
                )

    def _pulse(self):
        """Анимация пульсации ядра во время речи."""
        if self.is_speaking:
            self.pulse_size = 100 + int(15 * abs(((pygame.time.get_ticks() / 200) % 2) - 1))
        else:
            target = 100
            if self.pulse_size != target:
                self.pulse_size += 1 if self.pulse_size < target else -1
        self._draw_core()
        self.root.after(50, self._pulse)

    # ---------- Чат ----------
    def _add_message(self, role: str, text: str):
        is_user = role == "user"
        bubble = ctk.CTkFrame(
            self.chat_frame,
            fg_color="#1a2a3e" if is_user else "#0a2030",
            corner_radius=10,
        )
        bubble.pack(fill="x", padx=8, pady=4, anchor="e" if is_user else "w")

        label_text = "▸ ВЫ" if is_user else "◆ JARVIS"
        ctk.CTkLabel(
            bubble, text=label_text,
            font=ctk.CTkFont(family="Consolas", size=10, weight="bold"),
            text_color=COLOR_DIM if is_user else COLOR_ACCENT,
        ).pack(anchor="w", padx=12, pady=(8, 0))

        ctk.CTkLabel(
            bubble, text=text,
            font=ctk.CTkFont(size=13),
            text_color=COLOR_TEXT,
            wraplength=440, justify="left",
        ).pack(anchor="w", padx=12, pady=(2, 10))

        self.root.update_idletasks()
        self.chat_frame._parent_canvas.yview_moveto(1.0)

    def _set_status(self, text: str, color: str = None):
        self.core_status.configure(text=text, text_color=color or COLOR_DIM)

    # ---------- Действия ----------
    def _greet(self):
        greeting = (
            "Системы запущены, сэр. Все модули в норме. Чем могу быть полезен?"
            if self.client else
            "Системы запущены, сэр. Работаю в демо-режиме — для полноценного диалога нужен API-ключ Anthropic."
        )
        self._add_message("assistant", greeting)
        threading.Thread(target=lambda: self.voice.speak(
            greeting,
            on_start=self._on_speak_start,
            on_end=self._on_speak_end,
        ), daemon=True).start()

    def _on_speak_start(self):
        self.is_speaking = True
        self.root.after(0, lambda: self._set_status("SPEAKING", COLOR_ACCENT))

    def _on_speak_end(self):
        self.is_speaking = False
        self.root.after(0, lambda: self._set_status("STANDBY", COLOR_DIM))

    def _on_send(self):
        text = self.input_field.get().strip()
        if not text or self.is_speaking:
            return
        self.input_field.delete(0, "end")
        self._add_message("user", text)
        self._set_status("THINKING...", COLOR_ACCENT)
        threading.Thread(target=self._process, args=(text,), daemon=True).start()

    def _process(self, text: str):
        if self.client:
            answer = self._call_claude(text)
        else:
            answer = random.choice(FALLBACK_REPLIES)
        self.root.after(0, lambda: self._add_message("assistant", answer))
        self.voice.speak(answer, on_start=self._on_speak_start, on_end=self._on_speak_end)

    def _call_claude(self, text: str) -> str:
        try:
            self.chat_history.append({"role": "user", "content": text})
            response = self.client.messages.create(
                model=MODEL,
                max_tokens=300,
                system=[{
                    "type": "text",
                    "text": JARVIS_SYSTEM,
                    "cache_control": {"type": "ephemeral"},
                }],
                messages=self.chat_history,
            )
            answer = "".join(b.text for b in response.content if b.type == "text")
            self.chat_history.append({"role": "assistant", "content": answer})
            # Ограничим историю чтобы не разрасталась
            if len(self.chat_history) > 30:
                self.chat_history = self.chat_history[-30:]
            return answer
        except Exception as e:
            return f"Ошибка соединения с нейросетью, сэр: {str(e)[:100]}"

    def run(self):
        self.root.after(50, self._pulse)
        self.root.mainloop()


if __name__ == "__main__":
    if os.name == "nt":
        asyncio.set_event_loop_policy(asyncio.WindowsSelectorEventLoopPolicy())
    JarvisDemo().run()
