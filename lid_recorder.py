import tkinter as tk
import sounddevice as sd
import soundfile as sf
import numpy as np
import threading
import datetime
import os

# --- SETTINGS ---
SAVE_FOLDER = r"C:\Recordings"   # Predefined save folder
AUTO_START_HOUR = 9              # 9 AM (24-hour format)
AUTO_START_MINUTE = 0            # :00
SAMPLE_RATE = 44100
CHANNELS = 1                     # 1 = Mono (smaller files), 2 = Stereo

os.makedirs(SAVE_FOLDER, exist_ok=True)

class AutoRecorderApp:
    def __init__(self, root):
        self.root = root
        self.root.title("9 AM Auto Recorder")
        self.root.geometry("320x190")
        self.root.resizable(False, False)

        self.is_recording = False
        self.audio_data = []
        self.stream = None
        self.last_auto_date = None

        self.status_label = tk.Label(root, text="Status: Waiting for 09:00 AM...", font=("Arial", 11))
        self.status_label.pack(pady=15)

        self.record_btn = tk.Button(
            root, text="Start Recording Now", font=("Arial", 11, "bold"),
            bg="#d9534f", fg="white", width=20, height=2,
            command=self.toggle_recording
        )
        self.record_btn.pack(pady=5)

        self.folder_label = tk.Label(root, text=f"Saves to: {SAVE_FOLDER}", font=("Arial", 9), fg="gray")
        self.folder_label.pack(pady=8)

        # Start checking the clock for 9:00 AM
        self.check_schedule()

    def check_schedule(self):
        now = datetime.datetime.now()
        today = now.date()

        if (now.hour == AUTO_START_HOUR and now.minute == AUTO_START_MINUTE
                and self.last_auto_date != today and not self.is_recording):
            self.last_auto_date = today
            self.start_recording(auto=True)

        # Check again in 1 second
        self.root.after(1000, self.check_schedule)

    def toggle_recording(self):
        if not self.is_recording:
            self.start_recording(auto=False)
        else:
            self.stop_recording()

    def audio_callback(self, indata, frames, time, status):
        if self.is_recording:
            self.audio_data.append(indata.copy())

    def start_recording(self, auto=False):
        self.is_recording = True
        self.audio_data = []
        tag = "Auto-Recording..." if auto else "Recording..."
        self.status_label.config(text=f"Status: {tag}", fg="#d9534f")
        self.record_btn.config(text="Stop & Save", bg="#5cb85c")

        self.stream = sd.InputStream(
            samplerate=SAMPLE_RATE,
            channels=CHANNELS,
            callback=self.audio_callback
        )
        self.stream.start()

    def stop_recording(self):
        self.is_recording = False
        if self.stream:
            self.stream.stop()
            self.stream.close()

        self.status_label.config(text="Status: Saving...", fg="black")
        self.record_btn.config(state="disabled")
        threading.Thread(target=self.save_audio, daemon=True).start()

    def save_audio(self):
        if not self.audio_data:
            self.reset_ui("Status: Ready")
            return

        recording = np.concatenate(self.audio_data, axis=0)
        timestamp = datetime.datetime.now().strftime("%Y-%m-%d_%H-%M-%S")
        filepath = os.path.join(SAVE_FOLDER, f"recording_{timestamp}.wav")

        sf.write(filepath, recording, SAMPLE_RATE)
        self.reset_ui(f"Saved: recording_{timestamp}.wav")

    def reset_ui(self, message):
        self.root.after(0, lambda: self.status_label.config(text=message, fg="#333"))
        self.root.after(0, lambda: self.record_btn.config(text="Start Recording Now", bg="#d9534f", state="normal"))

if __name__ == "__main__":
    root = tk.Tk()
    app = AutoRecorderApp(root)
    root.mainloop()
