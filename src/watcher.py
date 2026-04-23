import time
import os
from watchdog.observers import Observer
from watchdog.events import FileSystemEventHandler

# Absolute imports from the project root
from src.main import index_file
from src.config import load_config

class ContextFSHandler(FileSystemEventHandler):
    def __init__(self):
        super().__init__()
        self.supported_extensions = ['.txt', '.md', '.csv', '.json', '.pdf']
        self._recent_events = {}

    def is_valid_file(self, filepath):
        """Check if we support this file and make sure we don't index our own database."""
        if '.chroma' in filepath or 'venv' in filepath: 
            return False 
        
        ext = os.path.splitext(filepath)[1].lower()
        return ext in self.supported_extensions

    def _debounce(self, filepath, delay=2.0) -> bool:
        """Prevent indexing the same file multiple times a second during Ctrl+S."""
        now = time.time()
        if filepath in self._recent_events and (now - self._recent_events[filepath] < delay):
            return False
        self._recent_events[filepath] = now
        return True

    def on_created(self, event):
        if not event.is_directory and self.is_valid_file(event.src_path):
            if self._debounce(event.src_path):
                print(f"\n👀 [Watcher] New file detected: {event.src_path}")
                time.sleep(0.5) 
                index_file(event.src_path)

    def on_modified(self, event):
        if not event.is_directory and self.is_valid_file(event.src_path):
            if self._debounce(event.src_path):
                 print(f"\n📝 [Watcher] File modification detected: {event.src_path}")
                 time.sleep(0.5)
                 index_file(event.src_path)

def start_watcher():
    """Starts the background daemon to watch ALL configured directories."""
    folders_to_watch = load_config()
    
    print("🚀 Starting ContextFS Watcher Daemon...")
    
    event_handler = ContextFSHandler()
    observer = Observer()
    
    # Register a watcher for every folder the user configured
    valid_folders = 0
    for folder in folders_to_watch:
        if os.path.exists(folder):
            # We use inotify (on Linux) under the hood for highly efficient monitoring
            observer.schedule(event_handler, folder, recursive=True)
            print(f"✅ Securely watching: {folder}")
            valid_folders += 1
        else:
            print(f"⚠️ Skipping missing folder: {folder}")
            
    if valid_folders == 0:
        print("No valid folders to watch! Please add a folder using the GUI.")
        return

    print("\nListening for OS events... (Press Ctrl+C to stop)")
    observer.start()
    try:
        while True:
            # Main thread sleeps, kernel does all the work!
            time.sleep(1)
    except KeyboardInterrupt:
        observer.stop()
        print("\nWatcher daemon gracefully stopped.")
    observer.join()

if __name__ == "__main__":
    start_watcher()
