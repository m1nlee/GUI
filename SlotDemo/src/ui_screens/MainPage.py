# Vị trí: src/ui_screens/MainPage.py
 
import json
from collections import defaultdict
from typing import Dict, Any, Optional
 
from PySide6.QtCore import Qt, Signal, QRectF
from PySide6.QtGui import QFont, QCursor, QPainter, QBrush, QColor, QPen
from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QFrame, QLabel, QPushButton, QSizePolicy,
    QGraphicsDropShadowEffect
)
 
# =============================================================================
# ## --- CẤU HÌNH VÀ HẰNG SỐ CHUNG ---
# =============================================================================
 
CHART_COLORS = {
    'RDR': '#D2D4D7',
    'CCC 1': '#00BFFF',
    'CCC 2': '#FF6363',
    'CCC 3': '#20B2AA',
    'CCC 4': '#FFD700',
    'CCC 5': '#4B0082',
    'CCC 6': '#556B2F',
    'CCC 7': '#FF7F50',
    'CCC 8': '#FF69B4',
}
 
 
# =============================================================================
# ## --- CÁC WIDGET TÙY CHỈNH (HELPER WIDGETS) ---
# =============================================================================
 
class ClickableLabel(QLabel):
    clicked = Signal()
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.setCursor(QCursor(Qt.PointingHandCursor))
    def mousePressEvent(self, event):
        self.clicked.emit()
 
class DashboardCard(QFrame):
    def __init__(self, title: str, content_widget: QWidget, subtitle_widget: Optional[QWidget] = None, show_filter_button: bool = False, parent=None):
        super().__init__(parent)
        self.setStyleSheet("DashboardCard { background-color: white; border-radius: 8px; }")
        shadow = QGraphicsDropShadowEffect(self)
        shadow.setBlurRadius(25); shadow.setXOffset(0); shadow.setYOffset(5)
        shadow.setColor(QColor(0, 0, 0, 30))
        self.setGraphicsEffect(shadow)
        layout = QVBoxLayout(self)
        layout.setContentsMargins(24, 20, 24, 24)
        layout.setSpacing(5)
        header_layout = QHBoxLayout(); header_layout.setSpacing(10)
        title_container = QVBoxLayout(); title_container.setSpacing(2)
        title_label = QLabel(title)
        font = QFont("Segoe UI", 16); font.setWeight(QFont.Weight.Bold)
        title_label.setFont(font); title_label.setStyleSheet("color: #212121;")
        title_container.addWidget(title_label)
        if subtitle_widget: title_container.addWidget(subtitle_widget)
        header_layout.addLayout(title_container)
        header_layout.addStretch()
        if show_filter_button:
            filter_button = QPushButton("🎛️")
            filter_button.setFixedSize(36, 36)
            filter_button.setStyleSheet("QPushButton { border: 1px solid #E0E0E0; border-radius: 8px; background-color: white; font-size: 18px; } QPushButton:hover { background-color: #F5F5F5; }")
            header_layout.addWidget(filter_button)
        layout.addLayout(header_layout)
        layout.addSpacing(10)
        if content_widget: layout.addWidget(content_widget, 1)
 
 
# =============================================================================
# ## --- BIỂU ĐỒ 1: SUCCESS RATE CHART ---
# =============================================================================
class SuccessRateChartWidget(QFrame):
    Y_AXIS_LABELS = [100, 80, 60, 40, 20, 0]
    PADDING_LEFT_PX = 40; CHART_TOP_MARGIN = 20
    BAR_WIDTH_ACTUAL = 20; WINDOW_SIZE = 200
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Expanding)
        self.setMinimumSize(300, 220)
        self.setStyleSheet("background-color: white; border: none;")
        self.session_results = defaultdict(list)
        self.display_order = list(CHART_COLORS.keys())
    def update_data(self, json_string: str):
        try:
            data = json.loads(json_string)
            session_key = data.get("session")
            if session_key not in CHART_COLORS: return
            result = 1 if data.get("success", False) else 0
            self.session_results[session_key].append(result)
            if len(self.session_results[session_key]) > self.WINDOW_SIZE:
                self.session_results[session_key] = self.session_results[session_key][-self.WINDOW_SIZE:]
            self.update()
        except (json.JSONDecodeError, TypeError): pass
    def calculate_success_rate(self, session_key: str) -> float:
        results = self.session_results[session_key]
        if not results: return 0.0
        return (sum(results) / len(results)) * 100
    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing)
        w, h = self.width(), self.height()
        PLOT_BOTTOM_MARGIN = 30
        plot_area_height = h - self.CHART_TOP_MARGIN - PLOT_BOTTOM_MARGIN
        chart_base_y = self.CHART_TOP_MARGIN + plot_area_height
        if plot_area_height <= 0: return
        self._draw_y_axis(painter, plot_area_height)
        self._draw_bars_and_x_axis(painter, w, plot_area_height, chart_base_y)
    def _draw_y_axis(self, painter: QPainter, plot_area_height: int):
        painter.save()
        painter.setFont(QFont("Segoe UI", 9)); painter.setPen(QColor(150, 150, 150))
        num_y_steps = len(self.Y_AXIS_LABELS) - 1
        step_size = plot_area_height / num_y_steps if num_y_steps > 0 else 0
        grid_pen = QPen(QColor(230, 230, 230), 1)
        for i, label in enumerate(self.Y_AXIS_LABELS):
            y_pos = self.CHART_TOP_MARGIN + i * step_size
            rect = QRectF(0, y_pos - 8, self.PADDING_LEFT_PX - 5, 16)
            painter.drawText(rect, Qt.AlignRight | Qt.AlignVCenter, str(label))
            painter.setPen(grid_pen)
            painter.drawLine(self.PADDING_LEFT_PX, y_pos, self.width() - 15, y_pos)
            painter.setPen(QColor(150, 150, 150))
        painter.restore()
    def _draw_bars_and_x_axis(self, painter: QPainter, w: int, plot_h: int, base_y: int):
        painter.save()
        num_bars = len(self.display_order)
        total_drawing_area = w - self.PADDING_LEFT_PX - 15
        total_bar_width = num_bars * self.BAR_WIDTH_ACTUAL
        total_gap_space = total_drawing_area - total_bar_width
        gap_width = max(5, total_gap_space / num_bars if num_bars > 0 else 5)
        current_x = self.PADDING_LEFT_PX + gap_width / 2
        for session_key in self.display_order:
            percentage = self.calculate_success_rate(session_key)
            bar_height = (percentage / 100.0) * plot_h
            color = QColor(CHART_COLORS[session_key])
            painter.setBrush(color); painter.setPen(Qt.NoPen)
            painter.drawRect(QRectF(current_x, base_y - bar_height, self.BAR_WIDTH_ACTUAL, bar_height))
            rect = QRectF(current_x - 12.5, base_y + 5, 45, 18)
            painter.setPen(QColor(80, 80, 80)); painter.setFont(QFont("Segoe UI", 8))
            painter.drawText(rect, Qt.AlignCenter, session_key)
            current_x += self.BAR_WIDTH_ACTUAL + gap_width
        painter.restore()
 
# =============================================================================
# ## --- BIỂU ĐỒ 2: CCC RANGING SCATTER PLOT ---
# =============================================================================
class RangingScatterWidget(QFrame):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setStyleSheet("background-color: white; border: none;")
        self.setMinimumSize(300, 220)
        self.points = defaultdict(list)
        self.t0_ms = None
        self.max_points_per_series = 500
        self.VIEW_WINDOW_SECONDS = 15.0
        self.latest_timestamp_sec = self.VIEW_WINDOW_SECONDS
        self.y_min = 0.0; self.y_max = 120.0
    def update_data(self, json_string: str):
        try:
            data = json.loads(json_string)
            session = data.get("session")
            if not isinstance(session, str) or not session.startswith("CCC "): return
            if not data.get("success", False): return
            ts_ms = int(data["timestamp_ms"])
            dist = float(data["distance_cm"])
            if self.t0_ms is None: self.t0_ms = ts_ms
            x_sec = max(0.0, (ts_ms - self.t0_ms) / 1000.0)
            self.latest_timestamp_sec = max(self.latest_timestamp_sec, x_sec)
            series = self.points[session]
            series.append((x_sec, dist))
            cutoff_time = self.latest_timestamp_sec - self.VIEW_WINDOW_SECONDS * 1.5
            if len(series) > self.max_points_per_series:
                 self.points[session] = [(t, d) for t, d in series if t >= cutoff_time]
            self.update()
        except (json.JSONDecodeError, KeyError, ValueError, TypeError): pass
    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing)
        w, h = self.width(), self.height()
        left, top, right, bottom = 50, 10, w - 20, h - 35
        plot_w, plot_h = max(1, right - left), max(1, bottom - top)
        x_max = self.latest_timestamp_sec
        x_min = x_max - self.VIEW_WINDOW_SECONDS
        self._draw_grid_and_axes(painter, left, top, right, bottom)
        self._draw_axis_labels(painter, left, top, right, bottom, plot_h, x_min, x_max)
        # <<< SỬA LỖI 1.1: Truyền thêm biến 'top' vào hàm _draw_points >>>
        self._draw_points(painter, left, top, bottom, plot_w, plot_h, x_min, x_max)
    def _draw_grid_and_axes(self, p, l, t, r, b):
        p.save(); p.setPen(QPen(QColor(240, 240, 240), 1))
        for i in range(7): p.drawLine(l, t + i * (b-t) / 6, r, t + i * (b-t) / 6)
        p.setPen(QPen(QColor(180, 180, 180), 1.5)); p.drawLine(l, b, r, b); p.drawLine(l, t, l, b)
        p.restore()
    def _draw_axis_labels(self, p, l, t, r, b, ph, x_min, x_max):
        p.save(); p.setPen(QColor(100,100,100)); p.setFont(QFont("Segoe UI", 9))
        p.drawText(QRectF(l, b + 10, r - l, 20), Qt.AlignCenter, "Time (seconds)")
        p.save(); p.translate(15, t + ph / 2); p.rotate(-90)
        p.drawText(QRectF(-ph/2, -10, ph, 20), Qt.AlignCenter, "Distance (cm)")
        p.restore()
        for i in range(7):
            val = self.y_max - i * (self.y_max - self.y_min) / 6
            y_pos = t + i * ph / 6
            p.drawText(QRectF(0, y_pos - 10, l - 5, 20), Qt.AlignRight | Qt.AlignVCenter, f"{int(val)}")
        num_x_ticks = 7
        for i in range(num_x_ticks):
            val = x_min + i * (x_max - x_min) / (num_x_ticks - 1)
            x_pos = l + i * (r - l) / (num_x_ticks - 1)
            p.drawText(QRectF(x_pos - 20, b + 2, 40, 15), Qt.AlignCenter, f"{int(val)}")
        p.restore()
    # <<< SỬA LỖI 1.2: Thêm tham số 't' vào định nghĩa hàm >>>
    def _draw_points(self, p, l, t, b, pw, ph, x_min, x_max):
        p.save()
        p.setClipRect(l-2, t-2, pw+4, ph+4)
        x_range = max(x_max - x_min, 1.0)
        y_range = max(self.y_max - self.y_min, 1.0)
        for session, series in self.points.items():
            color = QColor(CHART_COLORS.get(session, "#555555"))
            p.setBrush(color); p.setPen(Qt.NoPen)
            visible_points = [(time, dist) for time, dist in series if x_min <= time <= x_max]
            for x, y in visible_points:
                px = l + ((x - x_min) / x_range) * pw
                py = b - ((y - self.y_min) / y_range) * ph
                p.drawEllipse(QRectF(px - 3, py - 3, 6, 6))
        p.restore()
 
# =============================================================================
# ## --- BIỂU ĐỒ 3: RADAR TIMESTAMPS CHART ---
# =============================================================================
class RadarTimestampsWidget(QFrame):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setStyleSheet("background-color: white; border: none;")
        self.setMinimumSize(300, 220)
        self.points_non_injected = []; self.points_injected = []
        self.max_points_per_series = 500; self.t0_ms = None; self.prev_ts_ms = None
        self.VIEW_WINDOW_SECONDS = 20.0; self.latest_timestamp_sec = self.VIEW_WINDOW_SECONDS
        self.y_min = 0.0; self.y_max = 12.0
    def update_data(self, json_string: str):
        try:
            data = json.loads(json_string)
            if data.get("session") != "RDR": return
            ts_ms = int(data["timestamp_ms"])
            is_valid_packet = data.get("ok_nok", 0) == 1
            if self.t0_ms is None: self.t0_ms = ts_ms
            if self.prev_ts_ms is None: self.prev_ts_ms = ts_ms; return
            interval_ms = max(0.0, ts_ms - self.prev_ts_ms)
            self.prev_ts_ms = ts_ms
            x_sec = max(0.0, (ts_ms - self.t0_ms) / 1000.0)
            self.latest_timestamp_sec = max(self.latest_timestamp_sec, x_sec)
            if is_valid_packet:
                is_injected = data.get("ni", "n") == "i"
                target_list = self.points_injected if is_injected else self.points_non_injected
                target_list.append((x_sec, interval_ms))
                cutoff_time = self.latest_timestamp_sec - self.VIEW_WINDOW_SECONDS * 1.5
                if len(target_list) > self.max_points_per_series:
                    if is_injected: self.points_injected = [(t, d) for t, d in target_list if t >= cutoff_time]
                    else: self.points_non_injected = [(t, d) for t, d in target_list if t >= cutoff_time]
            self.update()
        except (json.JSONDecodeError, KeyError, ValueError, TypeError): pass
    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing)
        w, h = self.width(), self.height()
        left, top, right, bottom = 50, 10, w - 20, h - 35
        plot_w, plot_h = max(1, right - left), max(1, bottom - top)
        x_max = self.latest_timestamp_sec
        x_min = x_max - self.VIEW_WINDOW_SECONDS
        self._draw_grid_and_axes(painter, left, top, right, bottom)
        self._draw_axis_labels(painter, left, top, right, bottom, plot_h, x_min, x_max)
        # <<< SỬA LỖI 2.1: Truyền thêm biến 'top' vào hàm _draw_points >>>
        self._draw_points(painter, left, top, bottom, plot_w, plot_h, x_min, x_max)
    def _draw_grid_and_axes(self, p, l, t, r, b):
        p.save(); p.setPen(QPen(QColor(240, 240, 240), 1))
        for i in range(5): p.drawLine(l, t + i * (b-t) / 4, r, t + i * (b-t) / 4)
        p.setPen(QPen(QColor(180, 180, 180), 1.5)); p.drawLine(l, b, r, b); p.drawLine(l, t, l, b)
        p.restore()
    def _draw_axis_labels(self, p, l, t, r, b, ph, x_min, x_max):
        p.save(); p.setPen(QColor(100,100,100)); p.setFont(QFont("Segoe UI", 9))
        p.drawText(QRectF(l, b + 10, r-l, 20), Qt.AlignCenter, "Time (seconds)")
        p.save(); p.translate(15, t + ph / 2); p.rotate(-90)
        p.drawText(QRectF(-ph/2, -10, ph, 20), Qt.AlignCenter, "Radar Frame Interval")
        p.restore()
        for i in range(5):
            val = self.y_max - i * (self.y_max - self.y_min) / 4
            y_pos = t + i * ph / 4
            p.drawText(QRectF(0, y_pos - 10, l - 5, 20), Qt.AlignRight | Qt.AlignVCenter, f"{val:.1f}")
        num_x_ticks = 5
        for i in range(num_x_ticks):
            val = x_min + i * (x_max - x_min) / (num_x_ticks - 1)
            x_pos = l + i * (r - l) / (num_x_ticks - 1)
            p.drawText(QRectF(x_pos - 20, b + 2, 40, 15), Qt.AlignCenter, f"{int(val)}")
        p.restore()
    # <<< SỬA LỖI 2.2: Thêm tham số 't' vào định nghĩa hàm >>>
    def _draw_points(self, p, l, t, b, pw, ph, x_min, x_max):
        p.save()
        p.setClipRect(l-3, t-3, pw+6, ph+6)
        x_range = max(x_max - x_min, 1.0)
        y_range = max(self.y_max - self.y_min, 1.0)
        def to_px(x, y):
            px = l + ((x - x_min) / x_range) * pw; py = b - ((y - self.y_min) / y_range) * ph
            return px, py
        p.setPen(Qt.NoPen)
        p.setBrush(QColor("#B0B0B0")) # Non-injected
        visible_non_injected = [(time, dist) for time, dist in self.points_non_injected if x_min <= time <= x_max]
        for x, y in visible_non_injected:
            px, py = to_px(x, y); p.drawEllipse(QRectF(px - 3, py - 3, 6, 6))
        p.setBrush(QColor("#000000")) # Injected
        visible_injected = [(time, dist) for time, dist in self.points_injected if x_min <= time <= x_max]
        for x, y in visible_injected:
            px, py = to_px(x, y); p.drawEllipse(QRectF(px - 3, py - 3, 6, 6))
        p.restore()
 
# =============================================================================
# ## --- LỚP CHÍNH: MAIN PAGE ---
# =============================================================================
class MainPage(QWidget):
    config_api_call_request = Signal(dict)
    logic_link_clicked = Signal()
    back_to_welcome_requested = Signal()
    def __init__(self):
        super().__init__()
        self.setStyleSheet("background-color: transparent;")
        self.ranging_widget = RangingScatterWidget()
        self.success_rate_widget = SuccessRateChartWidget()
        self.timestamps_widget = RadarTimestampsWidget()
        root_layout = QVBoxLayout(self)
        root_layout.setContentsMargins(70, 30, 70, 50); root_layout.setSpacing(24)
        root_layout.addLayout(self._create_header_bar())
        root_layout.addWidget(self._create_ranging_card(), stretch=2)
        row2_layout = QHBoxLayout(); row2_layout.setSpacing(24)
        row2_layout.addWidget(self._create_success_rate_card(), stretch=1)
        row2_layout.addWidget(self._create_radar_timestamps_card(), stretch=1)
        root_layout.addLayout(row2_layout, stretch=1)
        back_link_layout = QHBoxLayout(); back_link_layout.addStretch()
        self.back_link = ClickableLabel("<i><u>Back</u></i>")
        self.back_link.setStyleSheet("color: #007BFF; font-size: 14px;")
        self.back_link.clicked.connect(self.back_to_welcome_requested.emit)
        back_link_layout.addWidget(self.back_link)
        root_layout.addLayout(back_link_layout)
    def update_data(self, json_string: str):
        self.success_rate_widget.update_data(json_string)
        self.ranging_widget.update_data(json_string)
        self.timestamps_widget.update_data(json_string)
    def _create_header_bar(self) -> QHBoxLayout:
        header_layout = QHBoxLayout()
        title_container = QVBoxLayout()
        title_label = QLabel("Slot Interleaving Demo")
        font_title = QFont("Segoe UI", 24, QFont.Weight.Bold); title_label.setFont(font_title)
        link_label = ClickableLabel("<a href='#' style='color:#007BFF; text-decoration:underline;'>Slot Interleaving Logic</a>")
        link_label.setFont(QFont("Segoe UI", 14)); link_label.clicked.connect(self.logic_link_clicked.emit)
        title_container.addWidget(title_label); title_container.addWidget(link_label)
        header_layout.addLayout(title_container)
        header_layout.addStretch()
        button_style = "QPushButton { background-color: #007BFF; color: white; font-weight: bold; border-radius: 6px; border: none; font-size: 14px; } QPushButton:hover { background-color: #0069D9; }"
        start_radar_btn = QPushButton("Start Radar"); start_radar_btn.setStyleSheet(button_style)
        start_radar_btn.setFixedSize(248, 42)
        start_radar_btn.clicked.connect(lambda: self.config_api_call_request.emit({"command": "start_radar"}))
        start_ranging_btn = QPushButton("Start Ranging"); start_ranging_btn.setStyleSheet(button_style)
        start_ranging_btn.setFixedSize(248, 42)
        start_ranging_btn.clicked.connect(lambda: self.config_api_call_request.emit({"command": "start_ranging"}))
        header_layout.addWidget(start_radar_btn); header_layout.addWidget(start_ranging_btn)
        return header_layout
    def _create_ranging_card(self) -> DashboardCard:
        return DashboardCard("CCC Ranging Distance and Timestamps", self.ranging_widget, show_filter_button=True)
    def _create_success_rate_card(self) -> DashboardCard:
        subtitle_text = f"Calculated as: number of valid slots per session ÷ 200 (total slots per session)"
        subtitle_label = QLabel(subtitle_text); subtitle_label.setStyleSheet("color: #666666; font-size: 11px;")
        return DashboardCard("Success Rate (%)", self.success_rate_widget, subtitle_widget=subtitle_label)
    def _create_radar_timestamps_card(self) -> DashboardCard:
        legend = QWidget(); legend_layout = QHBoxLayout(legend)
        legend_layout.setContentsMargins(0,0,0,0); legend_layout.setSpacing(15)
        dot_non_injected = QLabel("●"); dot_non_injected.setStyleSheet("color: #B0B0B0; font-size: 18px;")
        label_non_injected = QLabel("Non Injected"); label_non_injected.setStyleSheet("color: #666666; font-size: 11px;")
        dot_injected = QLabel("●"); dot_injected.setStyleSheet("color: #000000; font-size: 18px;")
        label_injected = QLabel("Injected"); label_injected.setStyleSheet("color: #666666; font-size: 11px;")
        legend_layout.addWidget(dot_non_injected); legend_layout.addWidget(label_non_injected)
        legend_layout.addWidget(dot_injected); legend_layout.addWidget(label_injected); legend_layout.addStretch()
        subtitle_text = "Radar frame interval is calculated by subtracting consecutive timestamps."
        subtitle_label = QLabel(subtitle_text); subtitle_label.setStyleSheet("color: #666666; font-size: 11px;")
        header_extra_content = QVBoxLayout(); header_extra_content.setSpacing(4)
        header_extra_content.addWidget(legend); header_extra_content.addWidget(subtitle_label)
        container_widget = QWidget(); container_widget.setLayout(header_extra_content)
        return DashboardCard("Radar Timestamps", self.timestamps_widget, subtitle_widget=container_widget)
    def apply_scale(self, s: float): pass