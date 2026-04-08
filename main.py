# main.py - نقطة البداية

import sys
import os

# إضافة المسار للنظام
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from gui.main_window import MainWindow

def main():
    print("🚀 Starting Smart Access Control System...")
    app = MainWindow()
    app.run()

if __name__ == "__main__":
    main()