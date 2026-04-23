import sys
import os
import subprocess
from PyQt6.QtWidgets import (QApplication, QWidget, QVBoxLayout, QHBoxLayout, 
                             QLineEdit, QPushButton, QListWidget, QListWidgetItem,
                             QStackedWidget, QLabel, QFileDialog, QFrame)
from PyQt6.QtCore import Qt, QPoint

# Absolute imports from backend
from src.main import search_files
from src.config import load_config, save_config

class SpotlightSearch(QWidget):
    def __init__(self):
        super().__init__()
        self.dragPos = None
        self.initUI()

    def initUI(self):
        # 1. Professional Frameless Setup
        self.setWindowFlags(Qt.WindowType.FramelessWindowHint | Qt.WindowType.WindowStaysOnTopHint)
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground)
        self.setFixedSize(700, 480)
        self.center()

        layout = QVBoxLayout()
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)

        # 2. Main Container (VS Code Dark Theme Palette)
        self.container = QFrame()
        self.container.setObjectName("container")
        self.container.setStyleSheet("""
            QFrame#container {
                background-color: #1e1e1e;
                border: 1px solid #3c3c3c;
                border-radius: 8px;
            }
        """)
        
        container_layout = QVBoxLayout(self.container)
        container_layout.setContentsMargins(0, 0, 0, 0)
        container_layout.setSpacing(0)

        # 3. Custom Title Bar (Allows standard dragging on borderless windows)
        self.title_bar = QWidget()
        self.title_bar.setFixedHeight(30)
        self.title_bar.setStyleSheet("""
            background-color: #252526; 
            border-top-left-radius: 8px; 
            border-top-right-radius: 8px; 
            border-bottom: 1px solid #3c3c3c;
        """)
        title_layout = QHBoxLayout(self.title_bar)
        title_layout.setContentsMargins(15, 0, 10, 0)
        
        app_title = QLabel("SmartSave Context Engine")
        app_title.setStyleSheet("color: #cccccc; font-size: 11px; font-family: 'Segoe UI', Arial;")
        title_layout.addWidget(app_title)
        title_layout.addStretch()

        self.close_btn = QPushButton("✕")
        self.close_btn.setFixedSize(25, 25)
        self.close_btn.setStyleSheet("""
            QPushButton { background-color: transparent; color: #cccccc; font-size: 14px; border: none; }
            QPushButton:hover { background-color: #e81123; color: white; border-radius: 4px; }
        """)
        self.close_btn.clicked.connect(self.close)
        title_layout.addWidget(self.close_btn)
        
        container_layout.addWidget(self.title_bar)
        
        # 4. Stacked Widget (Search vs Settings Screens)
        self.stack = QStackedWidget()
        
        self.search_widget = self.build_search_screen()
        self.settings_widget = self.build_settings_screen()
        
        self.stack.addWidget(self.search_widget)
        self.stack.addWidget(self.settings_widget)
        
        container_layout.addWidget(self.stack)
        layout.addWidget(self.container)
        self.setLayout(layout)

    # --- NATIVE WINDOW DRAG LOGIC ---
    def mousePressEvent(self, event):
        # Only allow dragging if they grab the top 40 pixels (the title bar)
        if event.button() == Qt.MouseButton.LeftButton and event.globalPosition().toPoint().y() - self.pos().y() < 40:
            self.dragPos = event.globalPosition().toPoint()

    def mouseMoveEvent(self, event):
        if self.dragPos:
            delta = event.globalPosition().toPoint() - self.dragPos
            self.move(self.pos() + delta)
            self.dragPos = event.globalPosition().toPoint()

    def mouseReleaseEvent(self, event):
        if event.button() == Qt.MouseButton.LeftButton:
            self.dragPos = None

    def center(self):
        qr = self.frameGeometry()
        cp = self.screen().availableGeometry().center()
        qr.moveCenter(cp)
        self.move(qr.topLeft())
        
    # --- SCREENS ---
    def build_search_screen(self):
        widget = QWidget()
        layout = QVBoxLayout(widget)
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(15)

        search_layout = QHBoxLayout()
        search_layout.setSpacing(10)
        
        self.search_box = QLineEdit()
        self.search_box.setPlaceholderText("Enter semantic query...")
        self.search_box.setStyleSheet("""
            QLineEdit {
                background-color: #3c3c3c;
                color: #cccccc;
                border: 1px solid #3c3c3c;
                padding: 6px 12px;
                font-size: 13px;
                font-family: 'Segoe UI', Arial, sans-serif;
            }
            QLineEdit:focus { border: 1px solid #007acc; }
        """)
        self.search_box.returnPressed.connect(self.perform_search)
        
        self.search_btn = QPushButton("Search")
        self.search_btn.setFixedSize(80, 32)
        self.search_btn.setStyleSheet("""
            QPushButton { background-color: #007acc; color: white; font-size: 12px; border: none; }
            QPushButton:hover { background-color: #0098ff; }
        """)
        self.search_btn.clicked.connect(self.perform_search)

        self.settings_btn = QPushButton("≡ Settings")
        self.settings_btn.setFixedSize(80, 32)
        self.settings_btn.setStyleSheet("""
            QPushButton { background-color: #333333; color: #cccccc; font-size: 12px; border: none; }
            QPushButton:hover { background-color: #444444; }
        """)
        self.settings_btn.clicked.connect(self.show_settings)
        
        search_layout.addWidget(self.search_box)
        search_layout.addWidget(self.search_btn)
        search_layout.addWidget(self.settings_btn)
        
        layout.addLayout(search_layout)

        self.results_list = QListWidget()
        self.results_list.setStyleSheet("""
            QListWidget { background-color: #1e1e1e; border: 1px solid #333333; outline: none; }
            QListWidget::item { color: #d4d4d4; padding: 12px; border-bottom: 1px solid #333333; font-size: 13px; }
            QListWidget::item:selected { background-color: #37373d; border-left: 3px solid #007acc; }
        """)
        self.results_list.itemDoubleClicked.connect(self.open_file) 
        self.results_list.keyPressEvent = self.search_list_key_press
        
        layout.addWidget(self.results_list)
        return widget
        
    def build_settings_screen(self):
        widget = QWidget()
        layout = QVBoxLayout(widget)
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(15)

        title = QLabel("Configuration: Monitored Volumes")
        title.setStyleSheet("color: #cccccc; font-size: 13px; font-weight: bold;")
        layout.addWidget(title)
        
        self.config_list = QListWidget()
        self.config_list.setStyleSheet("""
            QListWidget { background-color: #252526; border: 1px solid #333333; outline: none; }
            QListWidget::item { color: #cccccc; padding: 8px; font-size: 12px; }
            QListWidget::item:selected { background-color: #37373d; }
        """)
        layout.addWidget(self.config_list)
        
        btn_layout = QHBoxLayout()
        btn_layout.setSpacing(10)
        
        self.add_btn = QPushButton("Add Folder")
        self.add_btn.setStyleSheet("""
            QPushButton { background-color: #333333; color: #cccccc; padding: 6px 15px; border: none; font-size: 12px; } 
            QPushButton:hover { background-color: #444444; }
        """)
        self.add_btn.clicked.connect(self.add_folder)
        
        self.del_btn = QPushButton("Remove")
        self.del_btn.setStyleSheet("""
            QPushButton { background-color: #333333; color: #cccccc; padding: 6px 15px; border: none; font-size: 12px; } 
            QPushButton:hover { background-color: #444444; }
        """)
        self.del_btn.clicked.connect(self.remove_folder)
        
        self.save_btn = QPushButton("Save & Return")
        self.save_btn.setStyleSheet("""
            QPushButton { background-color: #007acc; color: white; padding: 6px 15px; border: none; font-size: 12px; } 
            QPushButton:hover { background-color: #0098ff; }
        """)
        self.save_btn.clicked.connect(self.save_and_return)
        
        btn_layout.addWidget(self.add_btn)
        btn_layout.addWidget(self.del_btn)
        btn_layout.addStretch()
        btn_layout.addWidget(self.save_btn)
        
        layout.addLayout(btn_layout)
        return widget
        
    def show_settings(self):
        self.config_list.clear()
        folders = load_config()
        self.config_list.addItems(folders)
        self.stack.setCurrentIndex(1)
        
    def add_folder(self):
        folder = QFileDialog.getExistingDirectory(self, "Select Folder to Watch")
        if folder:
            existing = [self.config_list.item(i).text() for i in range(self.config_list.count())]
            if folder not in existing:
                self.config_list.addItem(folder)
                
    def remove_folder(self):
        for item in self.config_list.selectedItems():
            self.config_list.takeItem(self.config_list.row(item))
            
    def save_and_return(self):
        folders = [self.config_list.item(i).text() for i in range(self.config_list.count())]
        save_config(folders)
        
        try:
            subprocess.run(['systemctl', '--user', 'restart', 'smartsave-daemon.service'])
        except Exception:
            pass
            
        self.stack.setCurrentIndex(0)
        self.search_box.setFocus()
        
    # --- Search Logic ---
    def perform_search(self):
        query = self.search_box.text().strip()
        self.results_list.clear()
        if not query:
            return
            
        self.results_list.addItem("Searching...")
        QApplication.processEvents()
        
        results = search_files(query)
        self.results_list.clear()
        
        if not results:
            self.results_list.addItem("No highly relevant matches found.")
            return
            
        for r in results:
            source = r['source']
            snippet = r['snippet'].replace("\n", " ").strip()
            if len(snippet) > 100:
                snippet = snippet[:100] + "..."
                
            item = QListWidgetItem()
            item.setText(f"{os.path.basename(source)}\n{snippet}")
            item.setData(Qt.ItemDataRole.UserRole, source)
            self.results_list.addItem(item)
            
        if self.results_list.count() > 0:
            self.results_list.setCurrentRow(0)

    def search_list_key_press(self, event):
        if event.key() == Qt.Key.Key_Return:
            item = self.results_list.currentItem()
            if item:
                self.open_file(item)
        elif event.key() == Qt.Key.Key_Up:
            super(QListWidget, self.results_list).keyPressEvent(event)
        elif event.key() == Qt.Key.Key_Down:
            super(QListWidget, self.results_list).keyPressEvent(event)
            
    def keyPressEvent(self, event):
        if event.key() == Qt.Key.Key_Escape:
            self.close()

    def open_file(self, item):
        filepath = item.data(Qt.ItemDataRole.UserRole)
        if filepath and os.path.exists(filepath):
            try:
                subprocess.run(['xdg-open', filepath])
                self.close() 
            except Exception as e:
                print(f"Failed to open {filepath}: {e}")

if __name__ == '__main__':
    app = QApplication(sys.argv)
    ex = SpotlightSearch()
    ex.show()
    ex.search_box.setFocus()
    sys.exit(app.exec())
