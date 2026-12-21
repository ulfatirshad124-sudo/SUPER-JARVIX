import sys
import subprocess
import webbrowser
from pathlib import Path

from PySide6.QtCore import Qt, QPropertyAnimation, QEasingCurve
from PySide6.QtGui import QColor, QFont
from PySide6.QtWidgets import (
    QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, QLabel,
    QLineEdit, QPushButton, QGridLayout, QMessageBox, QGraphicsDropShadowEffect,
    QFrame, QStackedWidget, QScrollArea
)

CHANNEL_URL = "https://www.youtube.com/@Jarvix_officials"
PASSWORD = "321"

def resource_dir():
    if getattr(sys, "frozen", False):
        return Path(sys._MEIPASS)
    return Path(__file__).resolve().parent

REG_DIR = resource_dir() / "regfiles"

class JarvixWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("JARVIX")
        self.setFixedSize(760, 540)
        self.setWindowFlags(Qt.FramelessWindowHint | Qt.Window)
        self.setAttribute(Qt.WA_TranslucentBackground)
        self.drag_pos = None

        shell = QFrame()
        shell.setObjectName("shell")
        shell.setStyleSheet("""
            QFrame#shell {
                background: qlineargradient(x1:0,y1:0,x2:1,y2:1,
                    stop:0 #090909, stop:0.55 #210909, stop:1 #080808);
                border: 1px solid #a51e2d;
                border-radius: 22px;
            }
            QLabel { color: #f5eeee; }
            QLabel#muted { color: #b98d92; }
            QLineEdit {
                background: #100d0e; color: white; border: 1px solid #8e1b2b;
                border-radius: 11px; padding: 12px; selection-background-color: #b51f35;
            }
            QPushButton {
                background: #211013; color: #fff1f2; border: 1px solid #9e1d30;
                border-radius: 12px; padding: 12px 16px; font-weight: 600;
            }
            QPushButton:hover { background: #651525; border: 1px solid #ff5368; }
            QPushButton:pressed { background: #a51e35; padding-top: 14px; }
            QPushButton#primary { background: #a51e35; border: 1px solid #f05265; }
            QPushButton#primary:hover { background: #c52a43; }
            QPushButton#close { padding: 5px 12px; border-radius: 10px; }
            QScrollArea { border: none; background: transparent; }
        """)
        shadow = QGraphicsDropShadowEffect()
        shadow.setBlurRadius(36)
        shadow.setOffset(0, 8)
        shadow.setColor(QColor(0, 0, 0, 210))
        shell.setGraphicsEffect(shadow)
        self.setCentralWidget(shell)

        outer = QVBoxLayout(shell)
        outer.setContentsMargins(24, 18, 24, 22)
        outer.setSpacing(12)

        top = QHBoxLayout()
        brand = QLabel("J A R V I X")
        brand.setFont(QFont("Segoe UI", 17, QFont.Bold))
        brand.setStyleSheet("color:#ff5268; letter-spacing:3px;")
        top.addWidget(brand)
        top.addStretch()
        close_btn = QPushButton("×")
        close_btn.setObjectName("close")
        close_btn.setFixedWidth(42)
        close_btn.clicked.connect(self.close)
        top.addWidget(close_btn)
        outer.addLayout(top)

        self.stack = QStackedWidget()
        outer.addWidget(self.stack, 1)
        self.login_page = self.make_login()
        self.main_page = self.make_main()
        self.stack.addWidget(self.login_page)
        self.stack.addWidget(self.main_page)
        self.stack.setCurrentWidget(self.login_page)

    def make_login(self):
        page = QWidget()
        layout = QVBoxLayout(page)
        layout.setAlignment(Qt.AlignCenter)
        layout.setSpacing(16)
        title = QLabel("ACCESS PORTAL")
        title.setAlignment(Qt.AlignCenter)
        title.setFont(QFont("Segoe UI", 25, QFont.Bold))
        title.setStyleSheet("color:#ff5368;")
        subtitle = QLabel("Enter password to continue")
        subtitle.setObjectName("muted")
        subtitle.setAlignment(Qt.AlignCenter)
        self.password_input = QLineEdit()
        self.password_input.setEchoMode(QLineEdit.Password)
        self.password_input.setPlaceholderText("Password")
        self.password_input.setFixedWidth(310)
        self.password_input.returnPressed.connect(self.check_password)
        login = QPushButton("UNLOCK")
        login.setObjectName("primary")
        login.setFixedWidth(310)
        login.clicked.connect(self.check_password)
        layout.addWidget(title)
        layout.addWidget(subtitle)
        layout.addSpacing(8)
        layout.addWidget(self.password_input, alignment=Qt.AlignCenter)
        layout.addWidget(login, alignment=Qt.AlignCenter)
        return page

    def make_main(self):
        page = QWidget()
        layout = QVBoxLayout(page)
        heading = QLabel("CONTROL PANEL")
        heading.setFont(QFont("Segoe UI", 21, QFont.Bold))
        heading.setStyleSheet("color:#ff5368;")
        note = QLabel("Select a profile. Every item is intentionally shown with a hidden label.")
        note.setObjectName("muted")
        layout.addWidget(heading)
        layout.addWidget(note)

        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        content = QWidget()
        grid = QGridLayout(content)
        grid.setSpacing(12)
        files = sorted(REG_DIR.glob("*.reg"), key=lambda p: p.name.lower())
        for i, path in enumerate(files):
            btn = QPushButton("-----")
            btn.setMinimumHeight(58)
            btn.setToolTip("Hidden profile")
            btn.clicked.connect(lambda checked=False, p=path: self.import_registry(p))
            grid.addWidget(btn, i // 3, i % 3)
        scroll.setWidget(content)
        layout.addWidget(scroll, 1)

        footer = QLabel("Registry changes can affect Windows settings. Review the confirmation before importing.")
        footer.setObjectName("muted")
        footer.setWordWrap(True)
        layout.addWidget(footer)
        return page

    def check_password(self):
        if self.password_input.text() == PASSWORD:
            self.password_input.clear()
            self.stack.setCurrentWidget(self.main_page)
        else:
            QMessageBox.warning(self, "Access denied", "Incorrect password.")
            self.password_input.selectAll()

    def import_registry(self, path):
        answer = QMessageBox.warning(
            self, "Confirm registry import",
            "This will ask Windows Registry Editor to import a settings file. "
            "Registry edits can change how Windows behaves. Create a restore point "
            "or registry backup first, and only continue if you understand the change.\n\n"
            "Continue?",
            QMessageBox.Yes | QMessageBox.No, QMessageBox.No
        )
        if answer != QMessageBox.Yes:
            return
        try:
            subprocess.Popen(["regedit.exe", str(path)])
            QMessageBox.information(
                self, "Import started",
                "Registry Editor has opened the selected file. Review its contents "
                "and confirm the import in Windows if you want to proceed."
            )
        except Exception as exc:
            QMessageBox.critical(self, "Could not open Registry Editor", str(exc))

    def mousePressEvent(self, event):
        if event.button() == Qt.LeftButton:
            self.drag_pos = event.globalPosition().toPoint() - self.frameGeometry().topLeft()
            event.accept()

    def mouseMoveEvent(self, event):
        if self.drag_pos and event.buttons() & Qt.LeftButton:
            self.move(event.globalPosition().toPoint() - self.drag_pos)
            event.accept()

    def mouseReleaseEvent(self, event):
        self.drag_pos = None

if __name__ == "__main__":
    # Open the requested channel in the user's default browser on startup.
    try:
        webbrowser.open(CHANNEL_URL, new=2)
    except Exception:
        pass
    app = QApplication(sys.argv)
    app.setStyle("Fusion")
    window = JarvixWindow()
    window.show()
    sys.exit(app.exec())
