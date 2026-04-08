# door_controller.py - التحكم في الباب

import threading
import time
from datetime import datetime

class DoorController:
    def __init__(self, auto_close_delay=5):
        self.is_open = False
        self.auto_close_delay = auto_close_delay
        self.close_timer = None
        self.callbacks = {
            'on_open': [],
            'on_close': [],
            'on_auto_close': []
        }
        self.failed_attempts = 0
        self.is_locked_out = False
        self.lockout_timer = None
    
    def add_callback(self, event, callback):
        """إضافة callback لحدث معين"""
        if event in self.callbacks:
            self.callbacks[event].append(callback)
    
    def _trigger_callbacks(self, event, **kwargs):
        for callback in self.callbacks.get(event, []):
            try:
                callback(**kwargs)
            except Exception as e:
                print(f"خطأ في callback: {e}")
    
    def open_door(self, reason="manual", auto_close=True):
        """فتح الباب"""
        if self.is_locked_out:
            return False, "النظام مقفل - محاولات كثيرة فاشلة"
        
        self.is_open = True
        self.failed_attempts = 0
        print(f"🚪 الباب مفتوح - السبب: {reason}")
        
        self._trigger_callbacks('on_open', reason=reason)
        
        # إلغاء المؤقت القديم
        if self.close_timer:
            self.close_timer.cancel()
        
        # مؤقت الإغلاق التلقائي
        if auto_close:
            self.close_timer = threading.Timer(
                self.auto_close_delay, 
                self._auto_close
            )
            self.close_timer.start()
        
        return True, "تم فتح الباب"
    
    def close_door(self, reason="manual"):
        """إغلاق الباب"""
        self.is_open = False
        print(f"🔒 الباب مغلق - السبب: {reason}")
        
        if self.close_timer:
            self.close_timer.cancel()
            self.close_timer = None
        
        self._trigger_callbacks('on_close', reason=reason)
        return True, "تم إغلاق الباب"
    
    def _auto_close(self):
        """الإغلاق التلقائي"""
        self.is_open = False
        self._trigger_callbacks('on_auto_close')
        self._trigger_callbacks('on_close', reason="auto_close")
        print("🔒 الباب أُغلق تلقائيًا")
    
    def panic_mode(self):
        """وضع الطوارئ - فتح فوري"""
        if self.close_timer:
            self.close_timer.cancel()
        self.is_open = True
        self.is_locked_out = False
        print("🚨 PANIC MODE - الباب مفتوح!")
        self._trigger_callbacks('on_open', reason="panic_mode")
        return True, "تم تفعيل وضع الطوارئ"
    
    def record_failed_attempt(self, max_attempts=3, lockout_duration=30):
        """تسجيل محاولة فاشلة"""
        self.failed_attempts += 1
        
        if self.failed_attempts >= max_attempts:
            self.is_locked_out = True
            print(f"🔴 النظام مقفل لـ {lockout_duration} ثانية")
            
            # إلغاء القفل بعد المدة
            if self.lockout_timer:
                self.lockout_timer.cancel()
            self.lockout_timer = threading.Timer(
                lockout_duration, 
                self._unlock_system
            )
            self.lockout_timer.start()
            
            return True  # تم القفل
        
        return False
    
    def _unlock_system(self):
        """إلغاء القفل"""
        self.is_locked_out = False
        self.failed_attempts = 0
        print("✅ تم إلغاء قفل النظام")
    
    def get_status(self):
        return {
            'is_open': self.is_open,
            'failed_attempts': self.failed_attempts,
            'is_locked_out': self.is_locked_out,
            'status_text': 'OPEN 🟢' if self.is_open else 'LOCKED 🔴'
        }