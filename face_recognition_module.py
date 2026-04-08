# face_recognition_module.py - وحدة التعرف على الوجه

import cv2
import numpy as np
import face_recognition
import os
import pickle
from datetime import datetime
from config import AUTHORIZED_DIR, FACE_RECOGNITION_TOLERANCE

class FaceRecognitionModule:
    def __init__(self, database):
        self.db = database
        self.known_face_encodings = []
        self.known_face_names = []
        self.known_face_ids = []
        self.load_known_faces()
    
    def load_known_faces(self):
        """تحميل الوجوه المعروفة من قاعدة البيانات"""
        self.known_face_encodings = []
        self.known_face_names = []
        self.known_face_ids = []
        
        users = self.db.get_all_users()
        for user in users:
            images = self.db.get_user_images(user['id'])
            for img_data in images:
                img_path = img_data['image_path']
                if os.path.exists(img_path):
                    try:
                        image = face_recognition.load_image_file(img_path)
                        encodings = face_recognition.face_encodings(image)
                        if encodings:
                            self.known_face_encodings.append(encodings[0])
                            self.known_face_names.append(user['name'])
                            self.known_face_ids.append(user['id'])
                    except Exception as e:
                        print(f"خطأ في تحميل صورة {img_path}: {e}")
        
        print(f"✅ تم تحميل {len(self.known_face_encodings)} وجه")
    
    def validate_face_image(self, image_path):
        """التحقق من جودة الصورة"""
        try:
            image = cv2.imread(image_path)
            if image is None:
                return False, "لا يمكن قراءة الصورة"
            
            rgb_image = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)
            face_locations = face_recognition.face_locations(rgb_image)
            
            if len(face_locations) == 0:
                return False, "لم يتم اكتشاف أي وجه"
            
            if len(face_locations) > 1:
                return False, "يوجد أكثر من وجه في الصورة"
            
            # التحقق من الإضاءة
            gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
            brightness = np.mean(gray)
            if brightness < 40:
                return False, "الصورة مظلمة جداً"
            if brightness > 230:
                return False, "الصورة ساطعة جداً"
            
            # التحقق من حجم الوجه
            top, right, bottom, left = face_locations[0]
            face_height = bottom - top
            face_width = right - left
            img_height, img_width = image.shape[:2]
            
            face_ratio = (face_height * face_width) / (img_height * img_width)
            if face_ratio < 0.05:
                return False, "الوجه صغير جداً في الصورة"
            
            return True, "صورة صالحة ✅"
            
        except Exception as e:
            return False, f"خطأ: {str(e)}"
    
    def recognize_face(self, frame):
        """التعرف على الوجه في الإطار"""
        rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        
        # اكتشاف مواقع الوجوه
        face_locations = face_recognition.face_locations(rgb_frame)
        
        if not face_locations:
            return [], []
        
        # استخراج الـ encodings
        face_encodings = face_recognition.face_encodings(rgb_frame, face_locations)
        
        results = []
        for face_encoding, face_location in zip(face_encodings, face_locations):
            name = "Unknown"
            confidence = 0.0
            user_id = None
            is_authorized = False
            
            if self.known_face_encodings:
                # مقارنة الوجه
                face_distances = face_recognition.face_distance(
                    self.known_face_encodings, face_encoding
                )
                
                matches = face_recognition.compare_faces(
                    self.known_face_encodings, 
                    face_encoding, 
                    tolerance=FACE_RECOGNITION_TOLERANCE
                )
                
                if True in matches:
                    best_match_idx = np.argmin(face_distances)
                    if matches[best_match_idx]:
                        name = self.known_face_names[best_match_idx]
                        user_id = self.known_face_ids[best_match_idx]
                        confidence = 1 - face_distances[best_match_idx]
                        is_authorized = True
            
            results.append({
                'location': face_location,
                'name': name,
                'confidence': confidence,
                'user_id': user_id,
                'is_authorized': is_authorized
            })
        
        return results, face_locations
    
    def draw_face_boxes(self, frame, results):
        """رسم مربعات حول الوجوه"""
        for result in results:
            top, right, bottom, left = result['location']
            
            # اللون حسب الحالة
            color = (0, 255, 0) if result['is_authorized'] else (0, 0, 255)
            
            # رسم المربع
            cv2.rectangle(frame, (left, top), (right, bottom), color, 2)
            
            # خلفية النص
            label = f"{result['name']} ({result['confidence']:.0%})"
            cv2.rectangle(frame, (left, bottom - 35), 
                         (right, bottom), color, cv2.FILLED)
            
            # النص
            cv2.putText(frame, label, (left + 6, bottom - 6),
                       cv2.FONT_HERSHEY_DUPLEX, 0.6, (255, 255, 255), 1)
        
        return frame
    
    def detect_spoofing(self, frame, face_location):
        """كشف محاولة الخداع (صورة على شاشة)"""
        top, right, bottom, left = face_location
        face_region = frame[top:bottom, left:right]
        
        if face_region.size == 0:
            return False
        
        # كشف الموارة (moire pattern) الناتجة عن الشاشات
        gray_face = cv2.cvtColor(face_region, cv2.COLOR_BGR2GRAY)
        
        # حساب التشابك (texture analysis)
        laplacian = cv2.Laplacian(gray_face, cv2.CV_64F)
        variance = laplacian.var()
        
        # لو الـ variance منخفض جداً → احتمال صورة مطبوعة أو على شاشة
        if variance < 50:
            return True  # محاولة خداع مشتبه بها
        
        return False
    
    def detect_tailgating(self, face_count):
        """كشف دخول أكثر من شخص"""
        return face_count > 1
    
    def encode_face_from_path(self, image_path):
        """استخراج encoding الوجه"""
        try:
            image = face_recognition.load_image_file(image_path)
            encodings = face_recognition.face_encodings(image)
            return encodings[0] if encodings else None
        except:
            return None
    
    def crop_face(self, image_path, output_path):
        """قص الوجه من الصورة"""
        image = cv2.imread(image_path)
        rgb_image = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)
        
        face_locations = face_recognition.face_locations(rgb_image)
        if face_locations:
            top, right, bottom, left = face_locations[0]
            # إضافة هامش
            margin = 30
            top = max(0, top - margin)
            left = max(0, left - margin)
            bottom = min(image.shape[0], bottom + margin)
            right = min(image.shape[1], right + margin)
            
            face_img = image[top:bottom, left:right]
            cv2.imwrite(output_path, face_img)
            return True
        return False