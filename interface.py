import os
import sys
from PySide6 import QtWidgets, QtGui, QtCore
import ctypes


class OutlinedLabel(QtWidgets.QLabel):
    def paintEvent(self, event):
        painter = QtGui.QPainter(self)
        painter.setRenderHint(QtGui.QPainter.RenderHint.Antialiasing)
        painter.setRenderHint(QtGui.QPainter.RenderHint.TextAntialiasing)

        path = QtGui.QPainterPath()

        metrics = QtGui.QFontMetrics(self.font())
        text_width = metrics.horizontalAdvance(self.text())

        x = (self.width() - text_width) / 2
        y = (self.height() - metrics.height()) / 2 + metrics.ascent()

        path.addText(x, y, self.font(), self.text())

        # Contorno nero
        stroker = QtGui.QPainterPathStroker()
        stroker.setWidth(2.5)

        outline = stroker.createStroke(path)

        painter.setPen(QtCore.Qt.PenStyle.NoPen)
        painter.setBrush(QtGui.QColor("black"))
        painter.drawPath(outline)

        # Testo bianco
        painter.setBrush(QtGui.QColor("white"))
        painter.drawPath(path)


class LyricViewer(QtWidgets.QWidget):
    def __init__(self):
        super().__init__()

        self.setWindowTitle("LyriGlass")
        self.resize(800, 200)

        # Finestra trasparente, senza bordi e senza taskbar
        self.setWindowFlags(
            QtCore.Qt.WindowType.FramelessWindowHint |
            QtCore.Qt.WindowType.WindowStaysOnTopHint |
            QtCore.Qt.WindowType.Tool
        )

        self.setAttribute(
            QtCore.Qt.WidgetAttribute.WA_TranslucentBackground
        )

        # Etichette
        self.previous = OutlinedLabel("")
        self.current = OutlinedLabel("")
        self.next = OutlinedLabel("")
        self.after_next = OutlinedLabel("")

        # Layout
        layout = QtWidgets.QVBoxLayout()
        layout.addWidget(self.previous)
        layout.addWidget(self.current)
        layout.addWidget(self.next)
        layout.addWidget(self.after_next)

        self.setLayout(layout)

        # Font
        font = QtGui.QFont()
        font.setPointSize(16)

        current_font = QtGui.QFont()
        current_font.setPointSize(24)
        current_font.setBold(True)

        self.previous.setFont(font)
        self.current.setFont(current_font)
        self.next.setFont(current_font)
        self.after_next.setFont(font)

        # Allineamento
        self.previous.setAlignment(QtCore.Qt.AlignmentFlag.AlignCenter)
        self.current.setAlignment(QtCore.Qt.AlignmentFlag.AlignCenter)
        self.next.setAlignment(QtCore.Qt.AlignmentFlag.AlignCenter)
        self.after_next.setAlignment(QtCore.Qt.AlignmentFlag.AlignCenter)

        # Aspetto grafico
        self.setStyleSheet("""
            QWidget#LyricViewer {
                background-color: rgba(15, 15, 20, 150);
                border-radius: 20px;
            }
        """)

        self.setObjectName("LyricViewer")

        # Modalità modifica
        self.editing = False

        self.setWindowFlag(
            QtCore.Qt.WindowType.WindowTransparentForInput,
            True
        )

        self.handle = QtWidgets.QLabel(self)
        self.handle.setFixedSize(20, 20)
        self.handle.move(500, 20)
        self.handle.setStyleSheet(
            "background-color: white; border-radius: 4px;"
        )
        self.handle.setCursor(QtCore.Qt.CursorShape.SizeAllCursor)
        self.handle.hide()
        self.handle.raise_()

        # Timer F8
        self.timer = QtCore.QTimer(self)
        self.timer.timeout.connect(self.check_f8)
        self.timer.start(30)

        # System Tray
        base_path = os.path.dirname(os.path.abspath(__file__))
        icon_path = os.path.join(base_path, "logo.ico")

        icon = QtGui.QIcon(icon_path)

        self.tray_icon = QtWidgets.QSystemTrayIcon(self)
        self.tray_icon.setIcon(icon)
        self.tray_icon.setToolTip("LyriGlass")

        self.tray_menu = QtWidgets.QMenu(self)

        show_action = self.tray_menu.addAction("Mostra / Nascondi")
        show_action.triggered.connect(self.toggle_visibility)

        exit_action = self.tray_menu.addAction("Esci")
        exit_action.triggered.connect(QtWidgets.QApplication.quit)

        self.tray_icon.setContextMenu(self.tray_menu)
        self.tray_icon.show()

    def mousePressEvent(self, event):
        if event.button() == QtCore.Qt.MouseButton.LeftButton:
            if ctypes.windll.user32.GetAsyncKeyState(0x77) & 0x8000:
                self.drag_pos = (
                    event.globalPosition().toPoint() - self.pos()
                )

    def toggle_visibility(self):
        self.setVisible(not self.isVisible())

    def mouseMoveEvent(self, event):
        if getattr(self, "drag_pos", None) is not None:
            if ctypes.windll.user32.GetAsyncKeyState(0x77) & 0x8000:
                self.move(
                    event.globalPosition().toPoint() - self.drag_pos
                )
            else:
                self.drag_pos = None

    def mouseReleaseEvent(self, event):
        self.drag_pos = None

    def check_f8(self):
        editing = bool(
            ctypes.windll.user32.GetAsyncKeyState(0x77) & 0x8000
        )

        if editing != self.editing:
            self.editing = editing
            self.handle.setVisible(editing)

            geometry = self.geometry()

            # Mantiene tutti i flag, incluso Tool
            flags = (
                QtCore.Qt.WindowType.FramelessWindowHint |
                QtCore.Qt.WindowType.WindowStaysOnTopHint |
                QtCore.Qt.WindowType.Tool
            )

            if not editing:
                flags |= QtCore.Qt.WindowType.WindowTransparentForInput

            self.setWindowFlags(flags)

            self.setGeometry(geometry)
            self.show()

            if not editing:
                self.drag_pos = None

    def update_lyrics(self, current_lines):
        self.previous.setText(current_lines[0])
        self.current.setText(current_lines[1])
        self.next.setText(current_lines[2])
        self.after_next.setText(current_lines[3])
