#!/usr/bin/env python3
"""
Retro Music Downloader v1.1 - Updated UI with CRT black background, CRT green accents,
classic terminal font, and orange-red warnings/errors.
"""
import tkinter as tk
from tkinter import ttk, filedialog, messagebox
import threading
import subprocess
import sys
import os
import time
import re
import logging
from pathlib import Path

# Retro color definitions
RETRO_COLORS = {
    "bg": "#000000",           # CRT black
    "panel": "#0d0d0d",        # Slightly lighter black for panels
    "header_text": "#33FF33",  # CRT green
    "button_bg": "#33FF33",    # CRT green
    "button_fg": "#000000",    # Black text on green buttons
    "entry_bg": "#0d0d0d",     # Panel background for entries
    "entry_fg": "#33FF33",     # CRT green text
    "accent": "#FF4500",       # Orange-red for errors/warnings
    "status_ok": "#33FF33",    # CRT green
    "status_error": "#FF4500", # Orange-red
    "progress_warning": "#FF4500"  # Orange-red
}

# Attempt to use a classic pixel/terminal font
try:
    RETRO_FONT = ("Press Start 2P", 10)
except:
    RETRO_FONT = ("Courier New", 10, "bold")

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('music_downloader.log'),
        logging.StreamHandler()
    ]
)

class MusicDownloaderGUI:
    def __init__(self):
        self.root = tk.Tk()
        self.download_path = str(Path.home() / "Downloads")
        self.setup_gui()

    def setup_gui(self):
        self.root.title("Retro Music Downloader v1.1")
        self.root.geometry("640x480")
        self.root.configure(bg=RETRO_COLORS["bg"])
        self.root.resizable(False, False)

        # Style configuration
        style = ttk.Style()
        style.theme_use('clam')
        style.configure('Green.Horizontal.TProgressbar',
                        troughcolor=RETRO_COLORS["panel"],
                        background=RETRO_COLORS["status_ok"],
                        thickness=20)
        style.map('Green.Horizontal.TProgressbar',
                  background=[('alternate', RETRO_COLORS["status_ok"])])

        # Main frame
        main = tk.Frame(self.root, bg=RETRO_COLORS["bg"])
        main.pack(fill='both', expand=True, padx=20, pady=20)

        # Title
        title = tk.Label(main,
                         text="RETRO MUSIC DOWNLOADER",
                         font=RETRO_FONT,
                         bg=RETRO_COLORS["bg"],
                         fg=RETRO_COLORS["header_text"])
        title.pack(pady=(0, 20))

        # Subtitle
        subtitle = tk.Label(main,
                            text="FLAC • MP3 320kbps • WAV",
                            font=RETRO_FONT,
                            bg=RETRO_COLORS["bg"],
                            fg=RETRO_COLORS["entry_fg"])
        subtitle.pack(pady=(0, 20))

        # Input field
        input_label = tk.Label(main,
                               text="Song Name or URL:",
                               font=RETRO_FONT,
                               bg=RETRO_COLORS["bg"],
                               fg=RETRO_COLORS["entry_fg"])
        input_label.pack(anchor='w')
        self.url_entry = tk.Entry(main,
                                  font=RETRO_FONT,
                                  bg=RETRO_COLORS["entry_bg"],
                                  fg=RETRO_COLORS["entry_fg"],
                                  insertbackground=RETRO_COLORS["entry_fg"],
                                  relief='flat')
        self.url_entry.pack(fill='x', pady=(0, 20), ipady=6)

        # Download path
        path_label = tk.Label(main,
                              text="Download Location:",
                              font=RETRO_FONT,
                              bg=RETRO_COLORS["bg"],
                              fg=RETRO_COLORS["entry_fg"])
        path_label.pack(anchor='w')
        path_frame = tk.Frame(main, bg=RETRO_COLORS["bg"])
        path_frame.pack(fill='x', pady=(0, 20))
        self.path_entry = tk.Entry(path_frame,
                                   font=RETRO_FONT,
                                   bg=RETRO_COLORS["entry_bg"],
                                   fg=RETRO_COLORS["entry_fg"],
                                   insertbackground=RETRO_COLORS["entry_fg"],
                                   relief='flat')
        self.path_entry.pack(side='left', fill='x', expand=True, ipady=6)
        self.path_entry.insert(0, self.download_path)
        browse = tk.Button(path_frame,
                           text="Browse",
                           font=RETRO_FONT,
                           bg=RETRO_COLORS["button_bg"],
                           fg=RETRO_COLORS["button_fg"],
                           relief='flat',
                           command=self.browse_path)
        browse.pack(side='right', padx=(10,0), ipady=6, ipadx=10)

        # Download button
        self.download_btn = tk.Button(main,
                                      text="▶ DOWNLOAD MUSIC ◀",
                                      font=RETRO_FONT,
                                      bg=RETRO_COLORS["button_bg"],
                                      fg=RETRO_COLORS["button_fg"],
                                      relief='flat',
                                      command=self.start_download)
        self.download_btn.pack(pady=(0,20), ipady=8, ipadx=20)

        # Progress
        self.progress = ttk.Progressbar(main,
                                        style='Green.Horizontal.TProgressbar',
                                        mode='determinate',
                                        maximum=100)
        self.progress.pack(fill='x', pady=(0,10))
        self.progress_label = tk.Label(main,
                                       text="Ready",
                                       font=RETRO_FONT,
                                       bg=RETRO_COLORS["bg"],
                                       fg=RETRO_COLORS["entry_fg"])
        self.progress_label.pack()

        # Status box
        status_label = tk.Label(main,
                                text="Status Log:",
                                font=RETRO_FONT,
                                bg=RETRO_COLORS["bg"],
                                fg=RETRO_COLORS["entry_fg"])
        status_label.pack(anchor='w', pady=(20,0))
        self.status_box = tk.Text(main,
                                  height=6,
                                  font=RETRO_FONT,
                                  bg=RETRO_COLORS["entry_bg"],
                                  fg=RETRO_COLORS["entry_fg"],
                                  relief='flat')
        self.status_box.pack(fill='both', expand=True, pady=(0,10))
        self.log("Welcome! Enter a song or URL and press ▶ DOWNLOAD MUSIC ◀")

    def browse_path(self):
        folder = filedialog.askdirectory(initialdir=self.download_path)
        if folder:
            self.download_path = folder
            self.path_entry.delete(0, tk.END)
            self.path_entry.insert(0, folder)

    def log(self, message, error=False):
        timestamp = time.strftime("%H:%M:%S")
        color = RETRO_COLORS["status_error"] if error else RETRO_COLORS["status_ok"]
        self.status_box.insert(tk.END, f"[{timestamp}] {message}\n")
        self.status_box.see(tk.END)

    def start_download(self):
        query = self.url_entry.get().strip()
        path = self.path_entry.get().strip()
        if not query:
            self.log("Error: Enter song name or URL", error=True)
            return
        if not os.path.isdir(path):
            self.log("Error: Invalid download path", error=True)
            return

        self.download_btn.config(state='disabled')
        self.progress_label.config(text="Downloading...")
        t = threading.Thread(target=self.download_worker, args=(query,path), daemon=True)
        t.start()

    def update_progress(self, percent):
        try:
            p = float(percent.strip('%'))
        except:
            p = 0.0
        self.progress['value'] = p
        self.progress_label.config(text=f"{int(p)}%")
        self.root.update_idletasks()

    def download_worker(self, query, path):
        self.log(f"Starting download: {query}")
        opts = {
            'format': 'bestaudio[ext=flac]/bestaudio',
            'outtmpl': os.path.join(path, '%(title)s.%(ext)s'),
            'postprocessors': [{'key':'FFmpegExtractAudio','preferredcodec':'flac'}],
            'progress_hooks': [lambda d: self.update_progress(d.get('_percent_str','0%'))]
        }
        import yt_dlp
        try:
            with yt_dlp.YoutubeDL(opts) as ydl:
                ydl.download([query])
            self.log("Download complete!", error=False)
        except Exception as e:
            self.log(f"Download failed: {e}", error=True)
        finally:
            self.download_btn.config(state='normal')
            self.progress_label.config(text="Ready")
            self.progress['value'] = 0

    def run(self):
        self.root.mainloop()

if __name__ == "__main__":
    MusicDownloaderGUI().run()
