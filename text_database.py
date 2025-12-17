#!/usr/bin/env python3
"""
Простая текстовая база данных для СБ-Сервис
"""

import os
import json
from datetime import datetime

class TextDatabase:
    """Простая текстовая база данных"""
    
    def __init__(self, base_dir="data"):
        self.base_dir = base_dir
        os.makedirs(base_dir, exist_ok=True)
        self.users_file = os.path.join(base_dir, "users.txt")
        self._ensure_file(self.users_file)
    
    def _ensure_file(self, filename):
        """Создает файл если его нет"""
        if not os.path.exists(filename):
            with open(filename, 'w', encoding='utf-8') as f:
                f.write('')
    
    def create_user(self, user_data):
        """Создание пользователя"""
        # Проверяем существование пользователя
        existing = self.get_user_by_email(user_data['email'])
        if existing:
            return None, "Пользователь с таким email уже существует"
        
        # Добавляем недостающие поля
        import bcrypt
        if 'password' in user_data:
            user_data['password'] = bcrypt.hashpw(
                user_data['password'].encode(), 
                bcrypt.gensalt()
            ).decode()
        
        user_data['id'] = str(len(self.get_all_users()) + 1)
        user_data['created_at'] = datetime.now().isoformat()
        user_data.setdefault('role', 'user')
        
        # Сохраняем пользователя
        users = self.get_all_users()
        users.append(user_data)
        
        try:
            with open(self.users_file, 'w', encoding='utf-8') as f:
                for user in users:
                    f.write(json.dumps(user, ensure_ascii=False) + '\n')
            return user_data, "Пользователь создан"
        except Exception as e:
            return None, f"Ошибка сохранения: {str(e)}"
    
    def get_user_by_email(self, email):
        """Получение пользователя по email"""
        users = self.get_all_users()
        for user in users:
            if user.get('email') == email:
                return user
        return None
    
    def get_all_users(self):
        """Получение всех пользователей"""
        users = []
        if os.path.exists(self.users_file) and os.path.getsize(self.users_file) > 0:
            try:
                with open(self.users_file, 'r', encoding='utf-8') as f:
                    for line in f:
                        line = line.strip()
                        if line:
                            users.append(json.loads(line))
            except:
                pass
        return users

# Глобальный экземпляр базы данных
db = TextDatabase()