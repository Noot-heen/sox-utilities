#!/usr/bin/env python3
"""
cutter-gui.py - Final Audio Player for cut.txt generation
Usage: cutter-gui my_audio.mp3
"""

import subprocess
import sys
import threading
import time
import tkinter as tk
from pathlib import Path
from tkinter import filedialog, simpledialog, ttk


class AudioCutterGUI:
    def __init__(self):
        self.root = tk.Tk()
        self.root.title("Cutter GUI - Audio Segment Tool")
        self.root.geometry("760x520")
        self.root.resizable(True, True)

        self.file = None
        self.cut_file = Path.cwd() / "cut.txt"
        self.process = None
        self.is_playing = False
        self.current_pos = 0.0
        self.duration = 0.0
        self.speed = 1.0
        self.dragging = False
        self.last_cut = 0.0
        self.update_thread = None

        self.setup_ui()
        self.auto_load_from_args()

    def setup_ui(self):
        top = tk.Frame(self.root, pady=10, padx=20)
        top.pack(fill="x")

        tk.Button(top, text="📂 Load Different File", command=self.load_file).pack(
            side="left"
        )

        self.filename_label = tk.Label(
            top, text="No file loaded", fg="gray", font=("Arial", 11)
        )
        self.filename_label.pack(side="left", padx=15)

        self.time_label = tk.Label(
            self.root, text="00:00 / 00:00", font=("Consolas", 16, "bold")
        )
        self.time_label.pack(pady=8)

        self.progress = ttk.Scale(
            self.root, from_=0, to=100, orient="horizontal", length=700
        )
        self.progress.pack(pady=8, padx=30)
        self.progress.bind("<B1-Motion>", self.on_slider_drag)
        self.progress.bind("<ButtonRelease-1>", self.on_slider_release)

        self.portion_label = tk.Label(
            self.root,
            text="Portion since last cut: 00:00",
            font=("Arial", 11),
            fg="#2ecc71",
        )
        self.portion_label.pack(pady=4)

        speed_frame = tk.LabelFrame(self.root, text=" Playback Speed ", padx=15, pady=8)
        speed_frame.pack(pady=10, fill="x", padx=40)
        for s in [0.5, 0.75, 1.0, 1.25, 1.5, 2.0]:
            tk.Button(
                speed_frame,
                text=f"{s}x",
                width=7,
                command=lambda x=s: self.set_speed(x),
            ).pack(side="left", padx=6)

        self.play_btn = tk.Button(
            self.root,
            text="▶ Play",
            font=("Arial", 12, "bold"),
            height=2,
            width=16,
            command=self.toggle_play,
        )
        self.play_btn.pack(pady=12)

        btn_frame = tk.Frame(self.root)
        btn_frame.pack(pady=10)

        tk.Button(
            btn_frame,
            text="✂ Mark Cut (End Here)",
            bg="#e74c3c",
            fg="white",
            font=("Arial", 11, "bold"),
            height=2,
            width=20,
            command=self.mark_cut,
        ).pack(side="left", padx=8)

        tk.Button(
            btn_frame,
            text="📍 Add Custom Range",
            bg="#3498db",
            fg="white",
            font=("Arial", 11, "bold"),
            height=2,
            width=20,
            command=self.add_custom_range,
        ).pack(side="left", padx=8)

        self.status = tk.Label(self.root, text="Ready", fg="blue", font=("Arial", 10))
        self.status.pack(pady=10)

    def auto_load_from_args(self):
        if len(sys.argv) > 1:
            path = Path(sys.argv[1])
            if path.exists():
                self.load_audio_file(path)
            else:
                self.status.config(text=f"❌ File not found: {sys.argv[1]}")

    def load_file(self):
        path = filedialog.askopenfilename(
            filetypes=[("Audio files", "*.mp3 *.wav *.flac *.ogg *.m4a *.opus")]
        )
        if path:
            self.load_audio_file(Path(path))

    def load_audio_file(self, path: Path):
        self.file = path
        self.filename_label.config(text=path.name)
        self.current_pos = 0.0
        self.last_cut = 0.0
        self.get_duration()
        self.update_display()
        self.status.config(text=f"Loaded: {path.name}")

    def get_duration(self):
        try:
            result = subprocess.run(
                ["soxi", "-D", str(self.file)],
                capture_output=True,
                text=True,
                timeout=5,
            )
            self.duration = float(result.stdout.strip())
        except:
            self.duration = 0

    def set_speed(self, speed: float):
        self.speed = speed
        if self.is_playing:
            self.restart_playback()

    def toggle_play(self):
        if not self.file:
            self.status.config(text="Load a file first")
            return
        if self.is_playing:
            self.pause()
        else:
            self.play()

    def play(self):
        if self.process:
            self.process.terminate()

        cmd = [
            "sox",
            str(self.file),
            "-d",
            "trim",
            f"{self.current_pos:.3f}",
            "tempo",
            f"{self.speed:.2f}",
        ]

        self.process = subprocess.Popen(
            cmd, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL
        )
        self.is_playing = True
        self.play_btn.config(text="⏸ Pause")

        self.update_thread = threading.Thread(target=self.update_position, daemon=True)
        self.update_thread.start()

    def pause(self):
        if self.process:
            self.process.terminate()
            self.process = None
        self.is_playing = False
        self.play_btn.config(text="▶ Play")

    def restart_playback(self):
        was_playing = self.is_playing
        self.pause()
        if was_playing:
            time.sleep(0.15)  # Small delay for stability
            self.play()

    def on_slider_drag(self, event=None):
        if self.duration <= 0:
            return
        self.dragging = True
        self.current_pos = (self.progress.get() / 100.0) * self.duration
        self.update_display()

    def on_slider_release(self, event=None):
        self.dragging = False
        if self.is_playing:
            self.restart_playback()

    def update_position(self):
        while self.is_playing and self.process and not self.dragging:
            try:
                self.current_pos += 0.25 * self.speed
                if self.current_pos >= self.duration:
                    self.current_pos = self.duration
                    self.root.after(0, self.pause)
                    break

                self.root.after(0, self.update_display)
                time.sleep(0.25)
            except:
                break

    def update_display(self):
        """Update both time and portion labels"""
        # Time display
        c = f"{int(self.current_pos // 60):02d}:{int(self.current_pos % 60):02d}"
        t = f"{int(self.duration // 60):02d}:{int(self.duration % 60):02d}"
        self.time_label.config(text=f"{c} / {t}")

        # Progress bar
        if self.duration > 0:
            prog = min(100, (self.current_pos / self.duration) * 100)
            self.progress.set(prog)

        # Portion since last cut
        length = self.current_pos - self.last_cut
        txt = f"{int(length // 60):02d}:{int(length % 60):02d}"
        self.portion_label.config(text=f"Portion since last cut: {txt}")

    def mark_cut(self):
        if not self.file:
            return
        timestamp = (
            f"{int(self.current_pos // 60):02d}:{int(self.current_pos % 60):02d}"
        )

        with open(self.cut_file, "a", encoding="utf-8") as f:
            f.write(timestamp + "\n")

        self.last_cut = self.current_pos
        self.update_display()
        self.status.config(text=f"✓ Marked: {timestamp}")

    def add_custom_range(self):
        if not self.file:
            self.status.config(text="Load a file first")
            return

        start_str = simpledialog.askstring(
            "Custom Range",
            "Start time:",
            initialvalue=f"{int(self.last_cut // 60):02d}:{int(self.last_cut % 60):02d}",
        )
        if not start_str:
            return

        end_str = simpledialog.askstring(
            "Custom Range",
            "End time:",
            initialvalue=f"{int(self.current_pos // 60):02d}:{int(self.current_pos % 60):02d}",
        )
        if not end_str:
            return

        with open(self.cut_file, "a", encoding="utf-8") as f:
            f.write(f"{start_str.strip()}-{end_str.strip()}\n")
        self.status.config(text=f"✓ Custom range saved: {start_str}-{end_str}")

    def run(self):
        self.root.mainloop()


if __name__ == "__main__":
    app = AudioCutterGUI()
    app.run()
