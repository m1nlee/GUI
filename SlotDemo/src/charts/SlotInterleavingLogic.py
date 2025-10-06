# Vị trí: src/charts/SlotInterleavingLogic.py (ĐÃ CẬP NHẬT)
 
from PySide6.QtWidgets import QFrame, QVBoxLayout, QLabel
from PySide6.QtGui import QFont, QPixmap
from PySide6.QtCore import Qt, QSize
from pathlib import Path # <--- THÊM Path
 
class SlotInterleavingLogic(QFrame):
    def __init__(self, parent=None):
        super().__init__(parent)
       
        # Thiết lập giao diện cho pop-up
        self.setStyleSheet("""
            QFrame {
                background-color: white;
                border: 1px solid #B0B0B0;
                border-radius: 10px;
            }
        """)
       
        # Đảm bảo kích thước cố định ban đầu
        self.setFixedSize(800, 600)
 
        layout = QVBoxLayout(self)
        layout.setAlignment(Qt.AlignCenter)
        layout.setSpacing(20) # Thêm khoảng cách giữa tiêu đề và ảnh
       
        # 1. TIÊU ĐỀ
        title = QLabel("Slot Interleaving Logic")
        font = QFont("Segoe UI", 24, QFont.Weight.Bold)
        title.setFont(font)
        title.setAlignment(Qt.AlignCenter)
        layout.addWidget(title)
       
        # 2. TẢI VÀ THIẾT LẬP ẢNH
       
        # Sử dụng Path để xây dựng đường dẫn tương đối một cách an toàn
        # Giả định file này nằm trong src/charts, nên cần đi lên 3 cấp để về thư mục gốc
        project_root = Path(__file__).resolve().parent.parent.parent
        image_path = project_root / "resource" / "images" / "Slot_Interleaving.png"
 
        # Tải ảnh gốc vào QPixmap và lưu lại
        self.original_pixmap = QPixmap(str(image_path))
       
        self.image_label = QLabel()
        self.image_label.setAlignment(Qt.AlignCenter)
       
        if self.original_pixmap.isNull():
            self.image_label.setText(f"Không thể tải ảnh: {image_path.name}")
        else:
            # Lưu kích thước gốc
            self.original_size = self.original_pixmap.size()
           
            # Đặt ảnh lần đầu theo kích thước hiện tại của frame
            # Ảnh sẽ được scale tự động bằng resizeEvent.
            # Ta gọi resizeEvent thủ công để scale lần đầu.
            self.resizeEvent(None) # Truyền None vì ta chỉ cần kích thước hiện tại
           
        layout.addWidget(self.image_label)
 
 
    def resizeEvent(self, event):
        """
        Ghi đè resizeEvent để đảm bảo ảnh được scale mỗi khi widget thay đổi kích thước.
        """
        super().resizeEvent(event)
       
        if self.original_pixmap.isNull():
            return
 
        # Lấy kích thước hiện tại của widget
        current_size = self.size()
       
        # Tính toán kích thước tối đa cho ảnh (trừ tiêu đề và padding)
        # Giả sử tiêu đề cao ~50px và tổng padding là 40px
        max_width = current_size.width() - 40
        max_height = current_size.height() - 100
       
        if max_width > 0 and max_height > 0:
            # Scale QPixmap:
            # Qt.KeepAspectRatio: Giữ nguyên tỷ lệ gốc của ảnh.
            # Qt.SmoothTransformation: Dùng thuật toán chất lượng cao khi scale.
            scaled_pixmap = self.original_pixmap.scaled(
                QSize(max_width, max_height),
                Qt.KeepAspectRatio,
                Qt.SmoothTransformation
            )
           
            self.image_label.setPixmap(scaled_pixmap)
            # Quan trọng: Điều chỉnh kích thước của QLabel theo kích thước ảnh đã scale
            # để layout có thể căn giữa ảnh.
            self.image_label.setFixedSize(scaled_pixmap.size())