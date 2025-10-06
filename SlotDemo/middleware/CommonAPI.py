# Vị trí: middleware/CommonAPI.py
 
from __future__ import annotations
 
import threading
import time
import random
from dataclasses import dataclass, field
from typing import Callable, Optional, Any
import json
from queue import Empty
 
# Giả định: Các import này có sẵn trong môi trường của bạn
from middleware.shared_queue import block_queue
# import middleware
# Giả định: Hàm tiện ích to_number có sẵn (hoặc sẽ được thay thế)
 
# Helper function to safely convert string to number (Assumed external function)
def to_number(s: str) -> Any:
    try:
        if '.' in s:
            return float(s)
        return int(s)
    except (ValueError, TypeError):
        return s # Trả về string nếu không phải số
 
@dataclass
class ItemMeta:
    index: int
    sessionid: Optional[int]
    injected: bool
    extra: dict = field(default_factory=dict)
 
 
@dataclass
class Item:
    """Normalized payload with attribute access for GUI: use item.field."""
    source: str            # "radar" | "ccc"
    session: str           # "RDR" | "CCC <id>"
    timestamp_ms: int
    distance_cm: int       # Đã thống nhất dùng kiểu INT
    success: bool
    meta: ItemMeta
 
 
class CommonAPI:
    """
    Middleware: Lớp trừu tượng hóa, tích hợp luồng giả lập/UART và chuẩn hóa
    dữ liệu thô từ block_queue thành Item cho GUI.
    """
 
    def __init__(self, data_callback: Callable[[Item], None]):
        self._data_callback = data_callback
        self._consumer_thread: Optional[threading.Thread] = None
        self._injector_thread: Optional[threading.Thread] = None
        self._stop_consumer = threading.Event()
        random.seed()
 
    # -------------------------- MOCK DATA INJECTOR (NEW) --------------------------- #
    def _mock_data_injector(self):
        """Mô phỏng UART Reader bằng cách tạo và đẩy JSON String thô vào block_queue."""
        print("[MOCK] Bắt đầu luồng giả lập dữ liệu JSON thô.")
       
        sources = ["CCC", "RDR"]
        timestamps = int(time.time() * 1000)
       
        while not self._stop_consumer.is_set():
            source_type = random.choice(sources)
           
            # 1. Tạo Payload Thô (Giả lập output của parse_line)
            if source_type == "CCC":
                session_id = random.randint(1, 8)
                distance_val = f"{random.randint(20, 90)}.{random.randint(0, 99):02d}"
                raw_payload = {
                    "type": "CCC",
                    "sessionid": session_id,
                    "timestamp": timestamps,
                    "index": random.randint(100, 500),
                    "ok_nok": random.choices([1, 0], weights=[0.9, 0.1], k=1)[0],
                    "distance": distance_val # Trường thô (string)
                }
            else: # RDR
                raw_payload = {
                    "type": "RDR",
                    "sessionid": 9,
                    "timestamp": timestamps,
                    "index": random.randint(100, 500),
                    "ok_nok": random.choices([1, 0], weights=[0.95, 0.05], k=1)[0],
                    "ni": random.choices(["n", "i"], weights=[0.8, 0.2], k=1)[0] # Trường thô
                }
           
            # 2. Đẩy JSON String thô vào Queue
            json_data = json.dumps(raw_payload)
            block_queue.put(json_data)
           
            timestamps += random.randint(15, 25) # Mô phỏng thời gian 40-60 Hz
            time.sleep(random.uniform(0.01, 0.02)) # Chờ 10-20ms
 
    # -------------------------- Consumer Logic --------------------------- #
    def _consumer_worker(self):
        """Luồng chính lấy dữ liệu JSON thô từ block_queue, in ra console và chuẩn hóa."""
        while not self._stop_consumer.is_set():
            try:
                json_data = block_queue.get(timeout=0.1)
               
                if json_data is None:
                    break
               
                raw_payload = json.loads(json_data)
               
                # In ra console theo yêu cầu (Got: {"type": "RDR", ...})
                print("Got:", json_data)
               
                item = self.data_function(raw_payload)
               
                self._data_callback(item)
               
                block_queue.task_done()
            except Empty:
                continue
            except json.JSONDecodeError as e:
                print(f"CommonAPI consumer error: Invalid JSON: {e}")
            except Exception as e:
                print(f"CommonAPI consumer error (unhandled): {e}")
               
        print("CommonAPI consumer thread stopped.")
       
    def start_data_streams(self):
        """Khởi động luồng tiêu thụ VÀ luồng giả lập dữ liệu nếu chưa chạy."""
        # 1. Khởi động Consumer (Lấy data từ queue)
        if self._consumer_thread is None or not self._consumer_thread.is_alive():
            self._stop_consumer.clear()
            self._consumer_thread = threading.Thread(target=self._consumer_worker, name="ConsumerWorker", daemon=True)
            self._consumer_thread.start()
       
        # 2. Khởi động Mock Injector (Đẩy data vào queue)
        if self._injector_thread is None or not self._injector_thread.is_alive():
             self._injector_thread = threading.Thread(target=self._mock_data_injector, name="InjectorWorker", daemon=True)
             self._injector_thread.start()
 
    # -------------------------- API HANDLERS (Called by MainWindow) --------------------------- #
   
    def start_radar(self) -> None:
        """Kích hoạt luồng Radar data (MOCK) và đảm bảo consumer chạy."""
        print("--- [MOCK API] Kích hoạt luồng dữ liệu ---")
        # Gọi middleware bên ngoài (giả định kích hoạt UART thật)
        # middleware.handle_radar_start()
        # Khởi động consumer và injector
        self.start_data_streams()
 
    def start_ccc_ranging(self) -> None:
        """Kích hoạt luồng CCC Ranging data (MOCK) và đảm bảo consumer chạy."""
        print("--- [MOCK API] Kích hoạt luồng dữ liệu ---")
        # Gọi middleware bên ngoài (giả định kích hoạt UART thật)
        # middleware.handle_ranging_start()
        # Khởi động consumer và injector
        self.start_data_streams()
 
    # ------------------------- Normalization --------------------------- #
    def data_function(self, payload) -> Item:
        """Normalize incoming raw payloads and return an Item."""
        if isinstance(payload, Item):
            return payload
 
        try:
            typ = str(payload.get("type", "")).upper()
            if typ == "RDR":
                source = "radar"
            elif typ == "CCC":
                source = "ccc"
            else:
                source = payload.get("source", "unknown")
 
            ts = payload.get("timestamp", payload.get("timestamp_ms", int(time.time() * 1000)))
            try:
                timestamp_ms = int(ts)
            except Exception:
                timestamp_ms = int(time.time() * 1000)
 
            ok = payload.get("ok_nok", payload.get("success", 1))
            try:
                success = bool(int(ok))
            except Exception:
                success = bool(ok)
 
            sess_id = payload.get("sessionid")
            try:
                sess_id_int = int(sess_id) if sess_id is not None else None
            except Exception:
                sess_id_int = None
 
            if source == "ccc":
                session_str = f"CCC {sess_id_int or 1}"
            elif source == "radar":
                session_str = "RDR"
            else:
                session_str = str(payload.get("session", "RDR"))
 
            # Xử lý Khoảng cách (distance_cm) và kiểu INT
            dist_cm = payload.get("distance_cm", payload.get("distance"))
            final_distance_cm = 0
            success_status_ok = success
 
            try:
                if dist_cm is None or str(dist_cm).upper() == "INV":
                    final_distance_cm = 0
                    if str(dist_cm).upper() == "INV":
                         success_status_ok = False
                else:
                    # Chuyển sang float trước rồi ép kiểu sang INT (lấy phần nguyên)
                    final_distance_cm = int(float(dist_cm))
                   
            except Exception:
                final_distance_cm = 0
                success_status_ok = False
 
            # Xử lý Injected/Normal (chủ yếu cho RDR)
            norm_inject = str(payload.get("normal/inject", "n")).strip().lower()
            injected = norm_inject not in ("n", "normal", "")
 
            idx = payload.get("index")
            try:
                index_val = int(idx) if idx is not None else 0
            except Exception:
                index_val = 0
 
            meta_extra = {}
            if isinstance(payload.get("meta"), dict):
                meta_extra = {k: v for k, v in payload["meta"].items() if k not in ("index", "sessionid", "injected")}
           
            return Item(
                source=source,
                session=session_str,
                timestamp_ms=timestamp_ms,
                distance_cm=final_distance_cm,
                success=success_status_ok,
                meta=ItemMeta(index=index_val, sessionid=sess_id_int, injected=injected, extra=meta_extra),
            )
        except Exception as exc:
            # print(f"CommonAPI.data_function normalization error: {exc}")
            return Item(
                source="unknown",
                session="RDR",
                timestamp_ms=int(time.time() * 1000),
                distance_cm=0,
                success=False,
                meta=ItemMeta(index=0, sessionid=None, injected=False),
            )
 
    # ---------------------------- Teardown ----------------------------- #
    def stop_all(self) -> None:
        """Dừng luồng tiêu thụ và giả lập dữ liệu."""
        if self._consumer_thread and self._consumer_thread.is_alive():
            self._stop_consumer.set()
            self._consumer_thread.join(timeout=1.0)
            self._consumer_thread = None
       
        if hasattr(self, '_injector_thread') and self._injector_thread and self._injector_thread.is_alive():
             self._stop_consumer.set()
             self._injector_thread.join(timeout=1.0)
             self._injector_thread = None
       
        print("CommonAPI: Đã dừng luồng tiêu thụ và giả lập.")
 
    def __del__(self) -> None:
        try:
            self.stop_all()
        except Exception:
            pass