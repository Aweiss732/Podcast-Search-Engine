import sys
import time
from PyQt5.QtWidgets import QTableWidget, QHeaderView, QApplication, QWidget, QVBoxLayout, QSpinBox, QHBoxLayout, QLineEdit, QCheckBox, QPushButton, QTextEdit, QLabel, QFrame, QDialog, QTableWidgetItem, QButtonGroup

from PyQt5.QtGui import QFont, QIcon
from PyQt5.QtCore import QPropertyAnimation, QRect
import ctypes
ctypes.windll.shell32.SetCurrentProcessExplicitAppUserModelID("myappid")
from searcher import Searcher
from PyQt5.QtCore import Qt
import threading

class SearchEngineUI(QWidget):
    def __init__(self, searcher):
        super().__init__()
        self.init_ui()
        self.searcher = searcher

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
        self.clip_length_input.setRange(30, 300)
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


        result_number_layout = QHBoxLayout()
        self.result_number_label = QLabel("Number of retrieved documents:", self)
        self.result_number_label.setFont(QFont("Arial", 12))
        self.result_number_label.setStyleSheet("color: #333333;")
        result_number_layout.addWidget(self.result_number_label)

        self.result_number_input = QSpinBox(self)
        self.result_number_input.setRange(10, 1000)
        self.result_number_input.setSingleStep(5)
        self.result_number_input.setValue(5)
        # self.result_number_input.setSuffix("s")
        self.result_number_input.setFont(QFont("Arial", 12))
        self.result_number_input.setStyleSheet(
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
        result_number_layout.addWidget(self.result_number_input)

        search_option_frame_layout.addLayout(result_number_layout)

        search_options_layout = QHBoxLayout()

        self.union_search_checkbox = QCheckBox("Union search", self)
        self.union_search_checkbox.setFont(QFont("Arial", 12))
        self.union_search_checkbox.setStyleSheet("color: #333333;")
        search_options_layout.addWidget(self.union_search_checkbox)

        self.intersection_search_checkbox = QCheckBox("Intersection search", self)
        self.intersection_search_checkbox.setFont(QFont("Arial", 12))
        self.intersection_search_checkbox.setStyleSheet("color: #333333;")
        search_options_layout.addWidget(self.intersection_search_checkbox)

        self.phrase_search_checkbox = QCheckBox("Phrase search", self)
        self.phrase_search_checkbox.setFont(QFont("Arial", 12))
        self.phrase_search_checkbox.setStyleSheet("color: #333333;")
        search_options_layout.addWidget(self.phrase_search_checkbox)

        self.fuzziness_search_checkbox = QCheckBox("Fuzziness search", self)
        self.fuzziness_search_checkbox.setFont(QFont("Arial", 12))
        self.fuzziness_search_checkbox.setStyleSheet("color: #333333;")
        search_options_layout.addWidget(self.fuzziness_search_checkbox)



        self.checkbox_group = QButtonGroup(self)
        self.checkbox_group.addButton(self.union_search_checkbox)
        self.checkbox_group.addButton(self.intersection_search_checkbox)
        self.checkbox_group.addButton(self.phrase_search_checkbox)
        self.checkbox_group.addButton(self.fuzziness_search_checkbox)
        self.checkbox_group.setExclusive(True)

        def store_selection(clicked_button):
            if clicked_button == self.union_search_checkbox:
                self.selected_option = "union"
            elif clicked_button == self.intersection_search_checkbox:
                self.selected_option = "intersection"
            elif clicked_button == self.phrase_search_checkbox:
                self.selected_option = "phrase"
            elif clicked_button == self.fuzziness_search_checkbox:
                self.selected_option = "fuzziness"

        self.checkbox_group.buttonClicked.connect(store_selection)

        search_option_frame_layout.addLayout(search_options_layout)
        layout.addWidget(search_option_frame)

        self.search_input = QLineEdit(self)
        self.search_input.setPlaceholderText("Input Search Query...")
        self.search_input.setFont(QFont("Arial", 12))
        self.search_input.setStyleSheet(
            """
            QLineEdit {
                border: 2px solid #cccccc;
                border-radius: 8px;
                padding: 10px;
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

        # self.result_area = QTextEdit(self)
        # self.result_area.setReadOnly(True)
        # self.result_area.setFont(QFont("Arial", 12))
        # self.result_area.setStyleSheet(
        #     """
        #     QTextEdit {
        #         border: 2px solid #cccccc;
        #         border-radius: 5px;
        #         padding: 5px;
        #         background-color: #ffffff;
        #     }
        #     """
        # )

        self.result_table = QTableWidget(self)
        self.result_table.setColumnCount(4)
        self.result_table.setHorizontalHeaderLabels(["Show Name", "Episode Name", "Duration[Start,End](s)", "Score"])
        self.result_table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.result_table.cellDoubleClicked.connect(self.show_detail_window)

        self.search_status_label = QLabel(self)
        self.search_status_label.setText("finished")
        self.search_status_label.hide()

        layout.addWidget(self.search_input)


        layout.addWidget(self.search_button)
        layout.addWidget(self.search_status_label)
        #layout.addWidget(self.result_area)
        layout.addWidget(self.result_table)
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

        self.search_status_label.setText("searching...")
        self.search_status_label.show()
        self.perform_search()
        self.perform_search()

    def perform_search(self):
        clip_length = self.clip_length_input.value()
        query_text = self.search_input.text()
        result_number = self.result_number_input.value()

        search_thread = threading.Thread(target=self.do_search, args=(query_text, clip_length, result_number))
        search_thread.start()

        # results = self.searcher.search(query_text)
        # completed = self.searcher.complete_segment(results)
        # completed = self.searcher.rerank_result(completed)
        #
        # self.completed_data = completed
        #
        # self.result_table.setRowCount(len(completed))
        # for row, clip in enumerate(completed):
        #     self.result_table.setItem(row, 0, QTableWidgetItem(str(clip.show_name)))
        #     self.result_table.setItem(row, 1, QTableWidgetItem(str(clip.episode_name)))
        #     self.result_table.setItem(row, 2, QTableWidgetItem(str(int(round(clip.time, 0)))+"["+str(clip.start)+","+str(clip.end)+"]"))
        #     self.result_table.setItem(row, 3, QTableWidgetItem(str(round(clip.score, 10))))

        # results = f"search result：\nsearch query：{query_text}\nclip length：{clip_length}s\n"
        # output = ""
        # j = 0
        # for clip in completed:
        #     output += "----------------------c-----------------------------\n"
        #     output += "PODCAST " + str(j) + "\n"
        #     output += "TRANSCRIPT:\\n " + clip.text + "\n"
        #     output += "SEGMENT DURATION: " + str(int(round(clip.time, 0))) + " secs\n"
        #     output += "SCORE: " + str(round(clip.score, 10)) + "\n"
        #     output += "id " + str(clip.show_id) + "\n"
        #     j += 1
        #
        # self.result_area.setText(output)

    def update_result_table(self):
        completed = self.completed_data

        self.result_table.setRowCount(len(completed))
        for row, clip in enumerate(completed):
            self.result_table.setItem(row, 0, QTableWidgetItem(str(clip.show_name)))
            self.result_table.setItem(row, 1, QTableWidgetItem(str(clip.episode_name)))
            self.result_table.setItem(row, 2, QTableWidgetItem(
                str(int(round(clip.time, 0))) + "[" + str(clip.start_time) + "," + str(clip.end_time) + "]"))
            self.result_table.setItem(row, 3, QTableWidgetItem(str(round(clip.score, 10))))

    def do_search(self, query_text, clip_length, result_number=10):
        start = time.time()
        results = self.searcher.search(query_text, result_number, self.selected_option) # phrase multi_search
        completed = self.searcher.complete_segment(results, clip_length)
        # completed = self.searcher.rerank_result(completed)

        self.completed_data = completed
        self.update_result_table()
        end = time.time()
        self.search_status_label.setText("finished in " + str(int(end - start)) + "s")


    def show_detail_window(self, row, _):
        clip = self.completed_data[row]
        detail_window = DetailWindow(clip.text, self)
        detail_window.show()




class DetailWindow(QDialog):
    def __init__(self, text, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Transcript Detail")
        self.resize(800, 500)

        self.setWindowFlags(Qt.Window | Qt.WindowMinMaxButtonsHint | Qt.WindowCloseButtonHint)

        self.setSizeGripEnabled(True)

        layout = QVBoxLayout()
        self.setLayout(layout)

        text_edit = QTextEdit(self)
        text_edit.setPlainText(text)
        text_edit.setReadOnly(True)
        layout.addWidget(text_edit)

if __name__ == "__main__":
    path = "podcast_transcripts"
    searcher = Searcher(path)

    app = QApplication(sys.argv)
    window = SearchEngineUI(searcher)
    window.show()
    sys.exit(app.exec_())
