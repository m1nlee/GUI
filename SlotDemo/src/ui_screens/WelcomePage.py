# Vị trí: src/ui_screens/WelcomePage.py
 
import sys
from pathlib import Path
from PySide6.QtWidgets import (
    QApplication, QWidget, QLabel, QPushButton, QFrame,
    QHBoxLayout, QVBoxLayout, QSizePolicy
)
from PySide6.QtGui import QPixmap, QFontDatabase, QFont
from PySide6.QtSvgWidgets import QSvgWidget
from PySide6.QtCore import Qt, QSize
 
class WelcomePage(QWidget):
    # Định nghĩa các kích thước cơ sở (base dimensions)
    BASE_WIDTH = 1440
    BASE_HEIGHT = 1024
    # BASE_HEADER_HEIGHT = 80
    BASE_FOOTER_HEIGHT = 132
    BASE_LOGO_WIDTH = 120
    BASE_LOGO_HEIGHT = 34
   
    BASE_IMAGE_WIDTH = 700
    BASE_IMAGE_HEIGHT = 877
    BASE_BUTTON_WIDTH = 248 # Kích thước cố định của nút Start/Next
    BASE_BUTTON_HEIGHT = 42
   
    # ## FINAL-TWEAK ##: Giảm lề trái để logo và text căn trái hơn nữa
    BASE_MARGIN_LEFT = 70
    BASE_MARGIN_TOP = 40
    BASE_MARGIN_RIGHT = 50
    BASE_MARGIN_BOTTOM = 40
   
    BASE_FONT_TITLE = 40
    BASE_FONT_SUBTITLE = 24
    BASE_FONT_BODY = 16
 
    # Style nút Start/Next đồng bộ với MainPage
    BUTTON_STYLE = """
        QPushButton {
            background-color: #007BFF;
            color: white;
            font-weight: bold;
            border-radius: 6px;
            border: none;
            font-size: 14px;
        }
        QPushButton:hover {
            background-color: #0069D9;
        }
    """
 
    def __init__(self):
        super().__init__()
        self._load_resources()
        self.setStyleSheet("background-color: #F6F9FE;")
        self._load_fonts()
        self._create_widgets()
        self._setup_layouts()
        self.apply_scale(1.0) # Vẫn gọi để thiết lập lần đầu
 
    def _load_resources(self):
        script_dir = Path(__file__).resolve().parent
        project_root = script_dir.parent.parent
        self.logo_path = project_root / "resource" / "logo" / "logo.svg"
        image_path = project_root / "resource" / "images" / "QPF5100.png"
        self.original_pixmap = QPixmap(str(image_path))
        self.font_regular_path = project_root / "resource" / "fonts" / "DIN-Regular.ttf"
        self.font_bold_path = project_root / "resource" / "fonts" / "DIN-Bold.ttf"
 
    def _load_fonts(self):
        font_id_reg = QFontDatabase.addApplicationFont(str(self.font_regular_path))
        font_id_bold = QFontDatabase.addApplicationFont(str(self.font_bold_path))
        if font_id_reg != -1 and font_id_bold != -1:
            self.font_family = QFontDatabase.applicationFontFamilies(font_id_reg)[0]
        else:
            self.font_family = "Segoe UI"
 
    def _create_widgets(self):
        """Khởi tạo các widget."""
        self.logo_widget = QSvgWidget(str(self.logo_path))
 
        self.footer_widget = QFrame()
        self.footer_widget.setStyleSheet("background-color: white;")
       
        # Thiết lập style và kích thước cố định cho nút Next
        self.next_button = QPushButton("Next")
        self.next_button.setCursor(Qt.PointingHandCursor)
        self.next_button.setStyleSheet(self.BUTTON_STYLE)
        self.next_button.setFixedSize(self.BASE_BUTTON_WIDTH, self.BASE_BUTTON_HEIGHT)
 
        self.title_label = QLabel("Welcome to QORVO’s slot<br>interleaving Demo!")
        self.s1_title = QLabel()
        self.s1_list = QLabel()
        self.s2_title = QLabel()
        self.s2_list = QLabel()
       
        self.s1_list.setWordWrap(True)
        self.s2_list.setWordWrap(True)
 
        self.image_label = QLabel()
        self.image_label.setAlignment(Qt.AlignCenter)
 
    def _setup_layouts(self):
        """Thiết lập cấu trúc layout."""
        self.main_layout = QVBoxLayout(self)
        self.main_layout.setContentsMargins(0, 0, 0, 0)
        self.main_layout.setSpacing(0)
 
 
        footer_layout = QHBoxLayout(self.footer_widget)
        footer_layout.addStretch()
        footer_layout.addWidget(self.next_button)
 
        left_panel_widget = QWidget()
        self.left_layout = QVBoxLayout(left_panel_widget)
        self.left_layout.addWidget(self.title_label)
        self.left_layout.addSpacing(20)
        self.left_layout.addWidget(self.s1_title)
        self.left_layout.addWidget(self.s1_list)
        self.left_layout.addWidget(self.s2_title)
        self.left_layout.addWidget(self.s2_list)
        self.left_layout.addStretch()
 
        self.central_layout = QHBoxLayout()
        self.central_layout.addWidget(left_panel_widget, 1)
        self.central_layout.addWidget(self.image_label, 0)
 
        self.main_layout.addLayout(self.central_layout)
        self.main_layout.addWidget(self.footer_widget)
 
    def resizeEvent(self, event):
        super().resizeEvent(event)
        # Tính toán scale factor để áp dụng cho các yếu tố CẦN thiết (như font, lề, ảnh)
        scale_factor = min(self.width() / self.BASE_WIDTH, self.height() / self.BASE_HEIGHT)
        self.apply_scale(scale_factor)
        # Nút Next sẽ không bị scale vì đã được setFixedSize và style cố định.
 
    def apply_scale(self, scale_factor):
        """Tính toán lại và áp dụng mọi kích thước, font, lề..."""
        # --- Scale Fonts ---
        font_title = QFont(self.font_family, int(self.BASE_FONT_TITLE * scale_factor))
        font_title.setWeight(QFont.Weight.Bold)
        self.title_label.setFont(font_title)
        self.title_label.setStyleSheet("color: #009EFF;")
       
        font_subtitle = QFont(self.font_family, int(self.BASE_FONT_SUBTITLE * scale_factor))
        font_subtitle.setWeight(QFont.Weight.Bold)
        self.s1_title.setFont(font_subtitle)
        self.s2_title.setFont(font_subtitle)
       
        font_body = QFont(self.font_family, int(self.BASE_FONT_BODY * scale_factor))
        self.s1_list.setFont(font_body)
        self.s2_list.setFont(font_body)
 
        self.s1_title.setText("For this Demo you will need:")
        self.s2_title.setText("In this Demo, you will be able to:")
 
        # ## FINAL-TWEAK ##: Dùng <ul><li> để xuống dòng và thụt lề đúng chuẩn
        list_style = "ul { margin: 0px; padding-left: 25px; }"
        self.s1_list.setText(f"<style>{list_style}</style>"
                             "<ul>"
                             "<li>At least two QPF5100Q HDKs</li>"
                             "<li>PC</li>"
                             "<li>Slot Interleaving Binary</li>"
                             "<li>Python Script</li>"
                             "</ul>")
       
        self.s2_list.setText(f"<style>{list_style}</style>"
                             "<ul>"
                             "<li><b>Explore Ranging Distance Over Time</b> seeing how each device’s "
                             "distance changes, revealing the slot pattern in action</li>"
                             "<li><b>Visualize Radar Timestamps</b></li>"
                             "<li><b>Evaluate Success Rate (%)</b></li>"
                             "</ul>")
 
        # --- Scale Widgets ---
        self.footer_widget.setFixedHeight(int(self.BASE_FOOTER_HEIGHT * scale_factor))
        self.logo_widget.setFixedSize(int(self.BASE_LOGO_WIDTH * scale_factor), int(self.BASE_LOGO_HEIGHT * scale_factor))
        # Nút Next không cần scale
 
        # --- Scale Image ---
        new_img_w = int(self.BASE_IMAGE_WIDTH * scale_factor)
        new_img_h = int(self.BASE_IMAGE_HEIGHT * scale_factor)
        self.image_label.setMinimumSize(new_img_w, new_img_h)
        scaled_pixmap = self.original_pixmap.scaled(new_img_w, new_img_h, Qt.KeepAspectRatio, Qt.SmoothTransformation)
        self.image_label.setPixmap(scaled_pixmap)
 
        # --- Scale Margins ---
        margin_l = int(self.BASE_MARGIN_LEFT * scale_factor)
        margin_t = int(self.BASE_MARGIN_TOP * scale_factor)
        margin_r = int(self.BASE_MARGIN_RIGHT * scale_factor)
        margin_b = int(self.BASE_MARGIN_BOTTOM * scale_factor)
       
        self.central_layout.setContentsMargins(margin_l, margin_t, margin_r, margin_b)
        self.footer_widget.layout().setContentsMargins(0, 0, margin_l, 0)