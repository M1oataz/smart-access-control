# database.py - قاعدة البيانات

import sqlite3
import os
from datetime import datetime
from config import DB_PATH

class Database:
    def __init__(self):
        self.db_path = DB_PATH
        self.init_database()
    
    def get_connection(self):
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        return conn
    
    def init_database(self):
        """إنشاء الجداول"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        # جدول المستخدمين
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                role TEXT DEFAULT 'user',
                added_date TEXT,
                is_active INTEGER DEFAULT 1,
                notes TEXT
            )
        ''')
        
        # جدول صور المستخدمين
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS user_images (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER,
                image_path TEXT,
                added_date TEXT,
                FOREIGN KEY (user_id) REFERENCES users(id)
            )
        ''')
        
        # جدول سجل الدخول
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS access_logs (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER,
                user_name TEXT,
                timestamp TEXT,
                status TEXT,
                confidence REAL,
                snapshot_path TEXT,
                rejection_reason TEXT,
                event_type TEXT DEFAULT 'access'
            )
        ''')
        
        conn.commit()
        conn.close()
    
    # ===== المستخدمون =====
    def add_user(self, name, role='user', notes=''):
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute('''
            INSERT INTO users (name, role, added_date, notes)
            VALUES (?, ?, ?, ?)
        ''', (name, role, datetime.now().strftime('%Y-%m-%d %H:%M:%S'), notes))
        user_id = cursor.lastrowid
        conn.commit()
        conn.close()
        return user_id
    
    def get_all_users(self):
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute('SELECT * FROM users WHERE is_active = 1')
        users = [dict(row) for row in cursor.fetchall()]
        conn.close()
        return users
    
    def get_user_by_id(self, user_id):
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute('SELECT * FROM users WHERE id = ?', (user_id,))
        user = cursor.fetchone()
        conn.close()
        return dict(user) if user else None
    
    def update_user(self, user_id, name, role, notes):
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute('''
            UPDATE users SET name=?, role=?, notes=? WHERE id=?
        ''', (name, role, notes, user_id))
        conn.commit()
        conn.close()
    
    def delete_user(self, user_id):
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute('UPDATE users SET is_active=0 WHERE id=?', (user_id,))
        conn.commit()
        conn.close()
    
    def search_users(self, query):
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute('''
            SELECT * FROM users 
            WHERE is_active=1 AND (name LIKE ? OR role LIKE ?)
        ''', (f'%{query}%', f'%{query}%'))
        users = [dict(row) for row in cursor.fetchall()]
        conn.close()
        return users
    
    # ===== صور المستخدمين =====
    def add_user_image(self, user_id, image_path):
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute('''
            INSERT INTO user_images (user_id, image_path, added_date)
            VALUES (?, ?, ?)
        ''', (user_id, image_path, datetime.now().strftime('%Y-%m-%d %H:%M:%S')))
        conn.commit()
        conn.close()
    
    def get_user_images(self, user_id):
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute('SELECT * FROM user_images WHERE user_id=?', (user_id,))
        images = [dict(row) for row in cursor.fetchall()]
        conn.close()
        return images
    
    def delete_user_images(self, user_id):
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute('DELETE FROM user_images WHERE user_id=?', (user_id,))
        conn.commit()
        conn.close()
    
    # ===== سجل الدخول =====
    def add_log(self, user_name, status, confidence=0, 
                snapshot_path='', rejection_reason='', 
                user_id=None, event_type='access'):
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute('''
            INSERT INTO access_logs 
            (user_id, user_name, timestamp, status, confidence, 
             snapshot_path, rejection_reason, event_type)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        ''', (user_id, user_name, 
              datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
              status, confidence, snapshot_path, 
              rejection_reason, event_type))
        conn.commit()
        conn.close()
    
    def get_all_logs(self, limit=100):
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute('''
            SELECT * FROM access_logs 
            ORDER BY timestamp DESC LIMIT ?
        ''', (limit,))
        logs = [dict(row) for row in cursor.fetchall()]
        conn.close()
        return logs
    
    def get_stats(self):
        conn = self.get_connection()
        cursor = conn.cursor()
        
        cursor.execute("SELECT COUNT(*) FROM users WHERE is_active=1")
        total_users = cursor.fetchone()[0]
        
        cursor.execute("SELECT COUNT(*) FROM access_logs WHERE status='authorized'")
        authorized_count = cursor.fetchone()[0]
        
        cursor.execute("SELECT COUNT(*) FROM access_logs WHERE status='denied'")
        denied_count = cursor.fetchone()[0]
        
        cursor.execute('''
            SELECT * FROM access_logs 
            ORDER BY timestamp DESC LIMIT 1
        ''')
        last_access = cursor.fetchone()
        
        conn.close()
        return {
            'total_users': total_users,
            'authorized': authorized_count,
            'denied': denied_count,
            'last_access': dict(last_access) if last_access else None
        }