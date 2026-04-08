# camera_module.py - وحدة الكاميرا

import cv2
import threading
import numpy as np
from datetime import datetime
import os
from config import (CAMERA_WIDTH, CAMERA_HEIGHT, 
                    UNAUTHORIZED_LOG_DIR, CAMERA_FPS)

class CameraModule:
    def __init__(self):
        self.cap = None
        self.is_running = False
        self.current_frame = None
        self.frame_lock = threading.Lock()
        self.camera_thread = None
        self.frame_callbacks = []
        self.camera_index = 0
    
    def start_camera(self, camera_index=0):
        """تشغيل الكاميرا"""
        if self.is_running:
            self.stop_camera()
        
        self.camera_index = camera_index
        self.cap = cv2.VideoCapture(camera_index)
        
        if not self.cap.isOpened():
            return False, "فشل فتح الكاميرا"
        
        self.cap.set(cv2.CAP_PROP_FRAME_WIDTH, CAMERA_WIDTH)
        self.cap.set(cv2.CAP_PROP_FRAME_HEIGHT, CAMERA_HEIGHT)
        self.cap.set(cv2.CAP_PROP_FPS, CAMERA_FPS)
        
        self.is_running = True
        self.camera_thread = threading.Thread(
            target=self._capture_loop, daemon=True
        )
        self.camera_thread.start()
        
        return True, "تم تشغيل الكاميرا ✅"
    
    def stop_camera(self):
        """إيقاف الكاميرا"""
        self.is_running = False
        if self.camera_thread:
            self.camera_thread.join(timeout=2)
        if self.cap:
            self.cap.release()
            self.cap = None
        return True, "تم إيقاف الكاميرا"
    
    def _capture_loop(self):
        """حلقة التقاط الإطارات"""
        while self.is_running:
            if self.cap and self.cap.isOpened():
                ret, frame = self.cap.read()
                if ret:
                    with self.frame_lock:
                        self.current_frame = frame.copy()
                    
                    for callback in self.frame_callbacks:
                        try:
                            callback(frame)
                        except Exception as e:
                            pass
            
            cv2.waitKey(1)
    
    def get_current_frame(self):
        """الحصول على الإطار الحالي"""
        with self.frame_lock:
            if self.current_frame is not None:
                return self.current_frame.copy()
        return None
    
    def capture_snapshot(self, prefix="snapshot"):
        """التقاط لقطة وحفظها"""
        frame = self.get_current_frame()
        if frame is None:
            return None
        
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        filename = f"{prefix}_{timestamp}.jpg"
        filepath = os.path.join(UNAUTHORIZED_LOG_DIR, filename)
        
        cv2.imwrite(filepath, frame)
        return filepath
    
    def add_frame_callback(self, callback):
        """إضافة callback للإطارات"""
        self.frame_callbacks.append(callback)
    
    def remove_frame_callback(self, callback):
        if callback in self.frame_callbacks:
            self.frame_callbacks.remove(callback)
    
    def get_available_cameras(self):
        """الحصول على الكاميرات المتاحة"""
        available = []
        for i in range(5):
            cap = cv2.VideoCapture(i)
            if cap.isOpened():
                available.append(i)
                cap.release()
        return available
    
    def connect_ip_camera(self, url):
        """الاتصال بكاميرا IP"""
        return self.start_camera(url)
    
    def add_overlay_text(self, frame, text, position, 
                         color=(255, 255, 255), size=0.7):
        """إضافة نص على الإطار"""
        cv2.putText(frame, text, position,
                   cv2.FONT_HERSHEY_SIMPLEX, size, 
                   (0, 0, 0), 3)
        cv2.putText(frame, text, position,
                   cv2.FONT_HERSHEY_SIMPLEX, size, 
                   color, 1)
        return frame