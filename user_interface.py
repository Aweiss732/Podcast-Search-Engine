import sys
from PyQt5.QtWidgets import QApplication, QWidget, QVBoxLayout, QSpinBox, QHBoxLayout, QLineEdit, QCheckBox, QPushButton, QTextEdit, QLabel, QFrame
from PyQt5.QtGui import QFont, QIcon
from PyQt5.QtCore import QPropertyAnimation, QRect
import ctypes
ctypes.windll.shell32.SetCurrentProcessExplicitAppUserModelID("myappid")

class SearchEngineUI(QWidget):
    def __init__(self):
        super().__init__()
        self.init_ui()

    def init_ui(self):
        self.setWindowTitle("Search Engine")
        self.setWindowIcon(QIcon("icon.svg"))
        self.resize(1000, 800)
        self.setStyleSheet("background-color: #f5f5f5;")

        layout = QVBoxLayout()
        layout.setSpacing(15)

        search_option_frame = QFrame(self)
        search_option_frame.setFrameShape(QFrame.Box)
        search_option_frame.setStyleSheet("border: 2px solid #cccccc; border-radius: 5px;")
        search_option_frame_layout = QVBoxLayout(search_option_frame)

        clip_layout = QHBoxLayout()
        self.clip_length_label = QLabel("Clip length(s):", self)
        self.clip_length_label.setFont(QFont("Arial", 12))
        self.clip_length_label.setStyleSheet("color: #333333;")
        clip_layout.addWidget(self.clip_length_label)

        self.clip_length_input = QSpinBox(self)
        self.clip_length_input.setRange(5, 120)
        self.clip_length_input.setSingleStep(5)
        self.clip_length_input.setValue(5)
        self.clip_length_input.setSuffix("s")
        self.clip_length_input.setFont(QFont("Arial", 12))
        self.clip_length_input.setStyleSheet(
            """
            QSpinBox {
                border: 2px solid #cccccc;
                border-radius: 5px;
                padding: 5px;
                background-color: #ffffff;
            }
            QSpinBox:focus {
                border: 2px solid #0078d7;
            }
            """
        )
        clip_layout.addWidget(self.clip_length_input)
        search_option_frame_layout.addLayout(clip_layout)

        search_options_layout = QHBoxLayout()

        self.phase_search_checkbox = QCheckBox("Phase search", self)
        self.phase_search_checkbox.setFont(QFont("Arial", 12))
        self.phase_search_checkbox.setStyleSheet("color: #333333;")
        search_options_layout.addWidget(self.phase_search_checkbox)

        self.rank_search_checkbox = QCheckBox("Rank search", self)
        self.rank_search_checkbox.setFont(QFont("Arial", 12))
        self.rank_search_checkbox.setStyleSheet("color: #333333;")
        search_options_layout.addWidget(self.rank_search_checkbox)

        search_option_frame_layout.addLayout(search_options_layout)
        layout.addWidget(search_option_frame)

        self.search_input = QLineEdit(self)
        self.search_input.setPlaceholderText("Input Search Query...")
        self.search_input.setFont(QFont("Arial", 12))
        self.search_input.setStyleSheet(
            """
            QLineEdit {
                border: 2px solid #cccccc;
                border-radius: 5px;
                padding: 5px;
                background-color: #ffffff;
            }
            QLineEdit:focus {
                border: 2px solid #0078d7;
            }
            """
        )

        self.search_button = QPushButton("Search", self)
        self.search_button.setFixedWidth(100)
        self.search_button.setFont(QFont("Arial", 12))
        self.search_button.setStyleSheet(
            """
            QPushButton {
                background-color: #0078d7;
                color: white;
                border: none;
                border-radius: 5px;
                padding: 5px;
            }
            QPushButton:hover {
                background-color: #005a9e;
            }
            QPushButton:pressed {
                background-color: #003f73;
            }
            """
        )
        self.search_button.clicked.connect(self.animate_button)

        self.result_area = QTextEdit(self)
        self.result_area.setReadOnly(True)
        self.result_area.setFont(QFont("Arial", 12))
        self.result_area.setStyleSheet(
            """
            QTextEdit {
                border: 2px solid #cccccc;
                border-radius: 5px;
                padding: 5px;
                background-color: #ffffff;
            }
            """
        )

        layout.addWidget(self.search_input)
        layout.addWidget(self.search_button)
        layout.addWidget(self.result_area)

        self.setLayout(layout)

    def animate_button(self):
        self.original_geometry = self.search_button.geometry()

        self.animation = QPropertyAnimation(self.search_button, b"geometry")
        self.animation.setDuration(50)
        self.animation.setStartValue(self.original_geometry)
        self.animation.setEndValue(QRect(
            self.search_button.x() - 3,
            self.search_button.y() - 3,
            self.search_button.width() + 5,
            self.search_button.height() + 5
        ))

        self.animation.finished.connect(lambda: self.search_button.setGeometry(self.original_geometry))

        self.animation.start()
        self.perform_search()

    def perform_search(self):
        clip_length = self.clip_length_input.value()  # 获取 QSpinBox 的数值
        query_text = self.search_input.text()
        results = f"search result：\nsearch query：{query_text}\nclip length：{clip_length}s\n"
        self.result_area.setText(results)


if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = SearchEngineUI()
    window.show()
    sys.exit(app.exec_())