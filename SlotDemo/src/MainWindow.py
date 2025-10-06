# Vị trí: src/MainWindow.py
 
import json
from pathlib import Path
from typing import Dict, Any, Any as Item
 
from PySide6.QtCore import (
    QSize, Signal, QPropertyAnimation, QEasingCurve, QPoint,
    QParallelAnimationGroup, Qt
)
from PySide6.QtGui import QCursor
from PySide6.QtWidgets import (
    QMainWindow, QWidget, QStackedWidget, QFrame, QHBoxLayout, QVBoxLayout
)
from PySide6.QtSvgWidgets import QSvgWidget
 
# Import các thành phần khác của ứng dụng
from src.ui_screens.WelcomePage import WelcomePage
from src.ui_screens.MainPage import MainPage
from src.charts.SlotInterleavingLogic import SlotInterleavingLogic
from middleware.CommonAPI import CommonAPI
 
 
# =============================================================================
# ## --- CÁC WIDGET TÙY CHỈNH (HELPER WIDGETS) ---
# =============================================================================
 
class OverlayWidget(QWidget):
    """Lớp phủ màu đen mờ để làm nền cho pop-up."""
    clicked = Signal()
 
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setStyleSheet("background-color: rgba(0, 0, 0, 150);")
        self.hide()
 
    def mousePressEvent(self, event):
        self.clicked.emit()
 
 
class AnimatedStackedWidget(QStackedWidget):
    """Một QStackedWidget tùy chỉnh với hiệu ứng trượt (slide)."""
    animation_finished = Signal()
 
    def __init__(self, parent=None):
        super().__init__(parent)
        self.m_speed = 500
        self.m_animation_type = QEasingCurve.Type.InOutCubic
        self.m_now, self.m_next, self.m_active = 0, 0, False
 
    def slide_to_index(self, index, direction="left"):
        if self.m_active or self.currentIndex() == index:
            return
        self.m_active = True
        self.m_next = index
        self.m_now = self.currentIndex()
        widget_now, widget_next = self.widget(self.m_now), self.widget(self.m_next)
        w = self.width()
        offset_now, offset_next = (-w, w) if direction == "left" else (w, -w)
        widget_next.setGeometry(0, 0, self.width(), self.height())
        widget_next.move(offset_next, 0)
        widget_next.show()
        widget_next.raise_()
        anim_now = QPropertyAnimation(widget_now, b"pos")
        anim_now.setDuration(self.m_speed)
        anim_now.setEasingCurve(self.m_animation_type)
        anim_now.setEndValue(QPoint(offset_now, 0))
        anim_next = QPropertyAnimation(widget_next, b"pos")
        anim_next.setDuration(self.m_speed)
        anim_next.setEasingCurve(self.m_animation_type)
        anim_next.setEndValue(QPoint(0, 0))
        self.anim_group = QParallelAnimationGroup(self)
        self.anim_group.addAnimation(anim_now)
        self.anim_group.addAnimation(anim_next)
        self.anim_group.finished.connect(self._animation_done)
        self.anim_group.start()
 
    def _animation_done(self):
        self.setCurrentIndex(self.m_next)
        self.widget(self.m_now).hide()
        self.widget(self.m_now).move(0, 0)
        self.m_active = False
        self.animation_finished.emit()
 
 
# =============================================================================
# ## --- LỚP CỬA SỔ CHÍNH (MAIN WINDOW) ---
# =============================================================================
 
class MainWindow(QMainWindow):
    BASE_WIDTH, BASE_HEIGHT = 1440, 1024
 
    # BƯỚC 1: Định nghĩa một tín hiệu. Nó sẽ mang theo dữ liệu dạng chuỗi (JSON).
    data_received_signal = Signal(str)
 
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Live CCC Ranging Dashboard QORVO")
        self.resize(self.BASE_WIDTH, self.BASE_HEIGHT)
        self.setMinimumSize(QSize(1280, 800))
 
        # --- Dựng Layout Chính ---
        main_container = QWidget()
        self.setCentralWidget(main_container)
       
        main_layout = QVBoxLayout(main_container)
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(0)
 
        self.header = self._create_header()
        main_layout.addWidget(self.header)
 
        self.stacked_widget = AnimatedStackedWidget()
        self.stacked_widget.setStyleSheet("background-color: #F6F9FE;")
        main_layout.addWidget(self.stacked_widget, 1)
 
        # --- Khởi tạo Các Trang Con (Screens) ---
        self.welcome_screen = WelcomePage()
        self.main_page_screen = MainPage()
        self.stacked_widget.addWidget(self.welcome_screen)
        self.stacked_widget.addWidget(self.main_page_screen)
 
        # --- Khởi tạo Lớp Phủ và Pop-up ---
        self.overlay = OverlayWidget(main_container)
        # SỬA LỖI: Cả overlay và popup phải có cùng parent là main_container
        self.logic_popup = SlotInterleavingLogic(main_container)
        self.logic_popup.hide()
 
        # --- Kết nối Tín hiệu và Khe (Signals & Slots) ---
        self._connect_signals()
 
        # --- Khởi tạo API (phải sau cùng để callback có thể phát tín hiệu) ---
        self.api = CommonAPI(self._data_callback_from_worker_thread)
 
    def _connect_signals(self):
        """Tập trung tất cả các kết nối tín hiệu vào một nơi."""
        # Điều hướng giữa các trang
        self.welcome_screen.next_button.clicked.connect(
            lambda: self.stacked_widget.slide_to_index(1, "left")
        )
        self.main_page_screen.back_to_welcome_requested.connect(
            lambda: self.stacked_widget.slide_to_index(0, "right")
        )
 
        # Hiển thị/ẩn pop-up
        self.main_page_screen.logic_link_clicked.connect(self.show_logic_overlay)
        self.overlay.clicked.connect(self.hide_logic_overlay)
 
        # Xử lý yêu cầu API từ MainPage
        self.main_page_screen.config_api_call_request.connect(self._handle_api_call_request)
 
        # BƯỚC 2: Kết nối tín hiệu từ luồng nền tới khe (slot) trên luồng chính.
        self.data_received_signal.connect(self.handle_data_on_main_thread)
 
    def _data_callback_from_worker_thread(self, data: Item) -> None:
        """
        Hàm này chạy trên LUỒNG NỀN.
        Nhiệm vụ duy nhất: xử lý dữ liệu thô và PHÁT TÍN HIỆU.
        Không được phép tương tác với UI ở đây.
        """
        try:
            payload_item = self.api.data_function(data)
            payload_dict = {
                "session": payload_item.session,
                "timestamp_ms": payload_item.timestamp_ms,
                "distance_cm": payload_item.distance_cm,
                "success": payload_item.success,
                "is_injected": payload_item.meta.injected,
                "source": payload_item.source
            }
            json_payload = json.dumps(payload_dict)
           
            # BƯỚC 3: Phát tín hiệu với dữ liệu đã xử lý.
            self.data_received_signal.emit(json_payload)
        except Exception as e:
            # Ghi lại lỗi nếu cần, nhưng không làm sập ứng dụng
            print(f"[Worker Thread Error] Failed to process data: {e}")
 
    def handle_data_on_main_thread(self, json_payload: str):
        """
        Hàm này là một KHE (SLOT) và luôn chạy trên LUỒNG CHÍNH.
        Mọi tương tác với UI (cập nhật widget, in ra console) đều an toàn ở đây.
        """
        # Cập nhật pop-up nếu nó đang hiển thị
        # if self.logic_popup.isVisible():
        #     self.logic_popup.update_data(json_payload)
 
        # Cập nhật trang hiện tại
        current_widget = self.stacked_widget.currentWidget()
        if hasattr(current_widget, 'update_data'):
            current_widget.update_data(json_payload)
 
    def _handle_api_call_request(self, cfg: Dict[str, Any]):
        """Xử lý yêu cầu gọi API (Start/Stop) từ MainPage."""
        command = cfg.get("command")
        if command == "start_radar":
            self.api.start_radar()
        elif command == "start_ranging":
            self.api.start_ccc_ranging()
        elif command == "stop_all":
            self.api.stop_all()
 
    def show_logic_overlay(self):
        """Hiển thị lớp phủ và pop-up, đảm bảo thứ tự xếp chồng."""
        container_rect = self.centralWidget().rect()
        self.overlay.setGeometry(container_rect)
        self.overlay.show()
 
        popup_rect = self.logic_popup.rect()
        center_point = container_rect.center()
        popup_rect.moveCenter(center_point)
        self.logic_popup.setGeometry(popup_rect)
        self.logic_popup.show()
 
        # Đảm bảo pop-up luôn nằm trên lớp phủ
        self.overlay.raise_()
        self.logic_popup.raise_()
 
    def hide_logic_overlay(self):
        """Ẩn lớp phủ và pop-up."""
        self.overlay.hide()
        self.logic_popup.hide()
 
    def _create_header(self) -> QFrame:
        """Tạo widget header chung cho ứng dụng."""
        header_frame = QFrame()
        header_frame.setFixedHeight(80)
        header_frame.setStyleSheet("background-color: white;")
 
        project_root = Path(__file__).resolve().parent.parent
        logo_path = str(project_root / "resource" / "logo" / "logo.svg")
        logo_widget = QSvgWidget(logo_path)
        logo_widget.setFixedSize(120, 34)
 
        layout = QHBoxLayout(header_frame)
        layout.setContentsMargins(70, 0, 70, 0)
        layout.addWidget(logo_widget)
        layout.addStretch()
        return header_frame
 
    def resizeEvent(self, event):
        """Cập nhật lại vị trí khi cửa sổ thay đổi kích thước."""
        super().resizeEvent(event)
        if self.overlay.isVisible():
            self.show_logic_overlay() # Gọi lại hàm để căn chỉnh lại
 
    def closeEvent(self, event):
        """Đảm bảo dừng tất cả các luồng nền khi đóng ứng dụng."""
        print("Closing application, stopping all workers...")
        self.api.stop_all()
        super().closeEvent(event)