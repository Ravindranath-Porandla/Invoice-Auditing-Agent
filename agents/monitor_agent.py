"""
Monitor Agent
-------------
Watches the incoming folder for new invoice files (.pdf, .png, .jpg, .jpeg, .docx).
When a new file is added, returns its full file path.
"""

import os
import time
from watchdog.observers import Observer
from watchdog.events import FileSystemEventHandler


class InvoiceMonitorAgent(FileSystemEventHandler):
    """
    Monitors a folder and emits the path of any newly added invoice file.
    """

    SUPPORTED_EXTENSIONS = (".pdf", ".png", ".jpg", ".jpeg", ".docx")

    def __init__(self, folder_path: str):
        self.folder_path = folder_path
        self.latest_file = None

    def on_created(self, event):
        """Triggered automatically when a file is created."""
        if not event.is_directory and event.src_path.lower().endswith(self.SUPPORTED_EXTENSIONS):
            print(f"[Monitor] 📥 New file detected: {event.src_path}")
            self.latest_file = event.src_path

    def watch_folder(self) -> str:
        """Continuously monitors a folder for new invoice files."""
        observer = Observer()
        observer.schedule(self, self.folder_path, recursive=False)
        observer.start()

        print(f"[Monitor] 👀 Watching folder: {self.folder_path}")
        try:
            while True:
                if self.latest_file:
                    file_path = self.latest_file
                    observer.stop()
                    observer.join()
                    return file_path
                time.sleep(1)
        except KeyboardInterrupt:
            observer.stop()
        observer.join()


# 🧪 TESTING
if __name__ == "__main__":
    folder = "data/incoming"
    monitor = InvoiceMonitorAgent(folder)
    print("[Monitor] Waiting for a new file...")
    new_file = monitor.watch_folder()
    print(f"[Monitor] ✅ Detected file: {new_file}")
