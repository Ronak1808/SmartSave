import os
import json

CONFIG_DIR = os.path.expanduser("~/.config/smartsave")
CONFIG_FILE = os.path.join(CONFIG_DIR, "config.json")

def _get_default_folders():
    """Generates the default smart folder paths."""
    root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    test_folder = os.path.join(root, "MyDocuments")
    
    # Create it if it doesn't exist
    if not os.path.exists(test_folder):
        os.makedirs(test_folder)
        
    return [test_folder]

def load_config() -> list[str]:
    """Returns a list of absolute folder paths that the daemon should watch."""
    if not os.path.exists(CONFIG_FILE):
        # First time running the app! Save the defaults.
        defaults = _get_default_folders()
        save_config(defaults)
        return defaults
        
    try:
        with open(CONFIG_FILE, 'r') as f:
            data = json.load(f)
            return data.get("watched_folders", _get_default_folders())
    except Exception as e:
        print(f"Error loading config: {e}")
        return _get_default_folders()

def save_config(folders: list[str]):
    """Saves the user's configured folders to the system."""
    if not os.path.exists(CONFIG_DIR):
        os.makedirs(CONFIG_DIR)
        
    try:
        with open(CONFIG_FILE, 'w') as f:
            json.dump({"watched_folders": folders}, f, indent=4)
        print("Settings successfully saved!")
    except Exception as e:
        print(f"Error saving config: {e}")
