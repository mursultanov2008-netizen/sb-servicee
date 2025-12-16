#!/usr/bin/env python3
"""
Упрощенный запуск сервера
"""

import sys
import os

# Добавляем текущую папку в путь
sys.path.append(os.path.dirname(__file__))

try:
    from server import run_server
    print("🚀 Запуск универсального сервера СБ-Сервис...")
    run_server()
except ImportError as e:
    print(f"❌ Ошибка импорта: {e}")
    print("Убедитесь, что файл server.py находится в той же папке")
    print("И установите зависимости: pip install -r requirements.txt")
    sys.exit(1)
except Exception as e:
    print(f"❌ Ошибка запуска: {e}")
    import traceback
    traceback.print_exc()
    sys.exit(1)