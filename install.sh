#!/bin/bash
echo "============================================="
echo " 🚀 Installing SmartSave to Linux...         "
echo "============================================="

# Get the absolute path to this project directory
PROJECT_DIR="$(pwd)"
VENV_PYTHON="$PROJECT_DIR/venv/bin/python3"
GUI_SCRIPT="$PROJECT_DIR/gui.py"
WATCHER_SCRIPT="$PROJECT_DIR/src/watcher.py"

if [ ! -f "$VENV_PYTHON" ]; then
    echo "❌ Error: Virtual environment not found. We cannot install without the AI libraries built."
    exit 1
fi

# 1. Create the Desktop Application Icon (Launcher)
APPS_DIR="$HOME/.local/share/applications"
mkdir -p "$APPS_DIR"
DESKTOP_ENTRY="$APPS_DIR/smartsave.desktop"

echo "📝 Writing Desktop Entry to $DESKTOP_ENTRY..."
cat > "$DESKTOP_ENTRY" <<EOL
[Desktop Entry]
Name=SmartSave Semantic Search
Comment=Search your local files using AI context instead of strictly filenames
Exec=$VENV_PYTHON $GUI_SCRIPT
Icon=system-search
Terminal=false
Type=Application
Categories=Utility;
EOL

chmod +x "$DESKTOP_ENTRY"
echo "✅ Desktop Entry generated successfully!"

# 2. Create the Systemd Background Service Daemon
SYSTEMD_DIR="$HOME/.config/systemd/user"
mkdir -p "$SYSTEMD_DIR"
SERVICE_FILE="$SYSTEMD_DIR/smartsave-daemon.service"

echo "📝 Writing Background Daemon to $SERVICE_FILE..."
cat > "$SERVICE_FILE" <<EOL
[Unit]
Description=SmartSave AI Background File Watcher
After=network.target

[Service]
Type=simple
WorkingDirectory=$PROJECT_DIR
Environment=PYTHONPATH=$PROJECT_DIR
ExecStart=$VENV_PYTHON $WATCHER_SCRIPT
Restart=on-failure
RestartSec=5

[Install]
WantedBy=default.target
EOL

echo "✅ Systemd service file generated!"

# 3. Connect to the Linux Kernel to start the service permanently
echo "🔄 Reloading Linux Systemd Manager..."
systemctl --user daemon-reload
systemctl --user enable smartsave-daemon.service
systemctl --user restart smartsave-daemon.service

echo "✅ Background Daemon officially started and enabled on boot!"
echo ""
echo "🎉 INSTALLATION COMPLETE! 🎉"
echo "You can now press the 'Super' (Windows) key and search for 'SmartSave' to launch the GUI!"
