#!/usr/bin/env python3
"""
УНИВЕРСАЛЬНЫЙ СЕРВЕР ДЛЯ СБ-СЕРВИС
Объединяет фронтенд, бэкенд API и базу данных
"""
import locale
locale.setlocale(locale.LC_ALL, 'en_US.UTF-8')
import http.server
import json
import os
import time
import hashlib
import re
import socket
import threading
import webbrowser
import sqlite3
from datetime import datetime
from urllib.parse import urlparse, parse_qs
import mimetypes
import sys
import bcrypt
import jwt
import sqlite3
from pathlib import Path

# Конфигурация
SECRET_KEY = "sb-service-secret-key-change-in-production"
DATABASE_FILE = "database.db"

class UniversalServerHandler(http.server.SimpleHTTPRequestHandler):
    """Обработчик для отдачи HTML и API с поддержкой базы данных"""
    
    # Время последнего запроса
    last_request_time = time.time()
    
    # Инициализация базы данных
    @classmethod
    def init_database(cls):
        """Инициализация SQLite базы данных"""
        try:
            conn = sqlite3.connect(DATABASE_FILE)
            cursor = conn.cursor()
            
            # Таблица пользователей
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS users (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    name TEXT NOT NULL,
                    email TEXT UNIQUE NOT NULL,
                    phone TEXT,
                    password TEXT NOT NULL,
                    role TEXT DEFAULT 'user',
                    created_at DATETIME DEFAULT CURRENT_TIMESTAMP
                )
            ''')
            
            # Таблица заявок
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS requests (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    user_id INTEGER,
                    name TEXT NOT NULL,
                    phone TEXT NOT NULL,
                    email TEXT,
                    service_type TEXT NOT NULL,
                    description TEXT,
                    status TEXT DEFAULT 'new',
                    city TEXT,
                    address TEXT,
                    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
                    FOREIGN KEY (user_id) REFERENCES users(id)
                )
            ''')
            
            # Таблица услуг
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS services (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    name TEXT NOT NULL,
                    description TEXT,
                    price TEXT,
                    category TEXT,
                    is_active INTEGER DEFAULT 1
                )
            ''')
            
            # Таблица портфолио
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS portfolio (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    title TEXT NOT NULL,
                    description TEXT,
                    image_url TEXT,
                    tags TEXT,
                    details TEXT,
                    is_active INTEGER DEFAULT 1
                )
            ''')
            
            # Проверяем наличие администратора
            cursor.execute("SELECT id FROM users WHERE email = ?", ('admin@sb-service.ru',))
            admin = cursor.fetchone()
            
            if not admin:
                # Хэшируем пароль администратора
                hashed_password = bcrypt.hashpw('admin123'.encode(), bcrypt.gensalt())
                cursor.execute('''
                    INSERT INTO users (name, email, password, role) 
                    VALUES (?, ?, ?, ?)
                ''', ('Администратор', 'admin@sb-service.ru', hashed_password, 'admin'))
                print("👑 Создан администратор: admin@sb-service.ru / admin123")
            
            # Добавляем тестовые услуги, если их нет
            cursor.execute("SELECT COUNT(*) FROM services")
            if cursor.fetchone()[0] == 0:
                test_services = [
                    ('Домофоны', 'Установка цифровых систем, ремонт и обслуживание', 'от 8 900 ₽', 'domofon'),
                    ('Видеонаблюдение', 'HD и 4K камеры, облачное хранение, круглосуточный мониторинг', 'от 15 900 ₽', 'video'),
                    ('Шлагбаумы', 'Автоматические системы, дистанционное управление, контроль доступа', 'от 32 900 ₽', 'shlagbaum')
                ]
                cursor.executemany('''
                    INSERT INTO services (name, description, price, category) 
                    VALUES (?, ?, ?, ?)
                ''', test_services)
                print("✅ Добавлены тестовые услуги")
            
            conn.commit()
            conn.close()
            print("✅ База данных инициализирована")
            
        except Exception as e:
            print(f"❌ Ошибка инициализации базы данных: {e}")
    
    def do_OPTIONS(self):
        """Обработка CORS preflight запросов"""
        self.send_response(200)
        self.send_cors_headers()
        self.end_headers()
    
    def do_GET(self):
        """Обработка GET запросов"""
        UniversalServerHandler.last_request_time = time.time()
        
        parsed_path = urlparse(self.path)
        path = parsed_path.path
        
        client_ip = self.client_address[0]
        print(f"📥 [{datetime.now().strftime('%H:%M:%S')}] {client_ip} -> {path}")
        
        # API эндпоинты
        if path.startswith('/api/'):
            self.handle_api_get(path)
        elif path == '/network-info':
            self.handle_network_info()
        elif path == '/qr-code':
            self.handle_qr_code()
        else:
            # Отдаем HTML/статические файлы
            self.handle_static_files(path)
    
    def do_POST(self):
        """Обработка POST запросов"""
        UniversalServerHandler.last_request_time = time.time()
        
        parsed_path = urlparse(self.path)
        path = parsed_path.path
        
        if path.startswith('/api/'):
            self.handle_api_post(path)
        else:
            self.send_error(404, "Файл не найден")
    
    def do_PUT(self):
        """Обработка PUT запросов"""
        parsed_path = urlparse(self.path)
        path = parsed_path.path
        
        if path.startswith('/api/'):
            self.handle_api_put(path)
    
    def do_DELETE(self):
        """Обработка DELETE запросов"""
        parsed_path = urlparse(self.path)
        path = parsed_path.path
        
        if path.startswith('/api/'):
            self.handle_api_delete(path)
    
    def log_message(self, format, *args):
        """Переопределяем логирование для красивого вывода"""
        timestamp = datetime.now().strftime('%H:%M:%S')
        print(f"📋 [{timestamp}] {self.client_address[0]} - {args[0]}")
    
    def handle_static_files(self, path):
        """Отдача HTML и статических файлов"""
        # Определяем базовую папку для файлов
        base_dir = os.path.dirname(__file__)
        
        # Если путь корневой, отдаем index.html
        if path == '/' or path == '' or path == '/index.html':
            file_path = os.path.join(base_dir, 'index.html')
        else:
            # Убираем начальный слэш
            if path.startswith('/'):
                path = path[1:]
            file_path = os.path.join(base_dir, path)
        
        # Проверяем существует ли файл
        if os.path.exists(file_path) and os.path.isfile(file_path):
            mime_type, _ = mimetypes.guess_type(file_path)
            if mime_type is None:
                mime_type = 'application/octet-stream'
            
            try:
                with open(file_path, 'rb') as file:
                    content = file.read()
                
                self.send_response(200)
                self.send_header('Content-Type', mime_type)
                self.send_cors_headers()
                self.send_header('Content-Length', str(len(content)))
                self.end_headers()
                self.wfile.write(content)
            except Exception as e:
                self.send_error(500, f"Ошибка чтения файла: {str(e)}")
        else:
            # Для SPA роутинга отдаем index.html
            if path.endswith('.html') or '.' not in path or path.startswith('#'):
                file_path = os.path.join(base_dir, 'index.html')
                if os.path.exists(file_path):
                    with open(file_path, 'rb') as file:
                        content = file.read()
                    
                    self.send_response(200)
                    self.send_header('Content-Type', 'text/html')
                    self.send_cors_headers()
                    self.send_header('Content-Length', str(len(content)))
                    self.end_headers()
                    self.wfile.write(content)
                else:
                    self.send_error(404, "index.html не найден")
            else:
                self.send_error(404, f"Файл не найден: {path}")
    
    def handle_network_info(self):
        """Информация о сети для отладки"""
        import platform
        
        info = {
            'client_ip': self.client_address[0],
            'server_ip': get_local_ip(),
            'server_hostname': socket.gethostname(),
            'platform': platform.platform(),
            'python_version': platform.python_version(),
            'timestamp': datetime.now().isoformat()
        }
        
        self.send_json_response(200, info)
    
    def handle_qr_code(self):
        """Генерация QR-кода для быстрого доступа"""
        ip = get_local_ip()
        port = getattr(self, 'server_port', 5001)
        url = f"http://{ip}:{port}"
        
        html = f'''
        <!DOCTYPE html>
        <html>
        <head>
            <title>QR-код для доступа</title>
            <meta name="viewport" content="width=device-width, initial-scale=1.0">
            <style>
                body {{ font-family: Arial; text-align: center; padding: 20px; }}
                h1 {{ color: #1E3A8A; }}
                .url {{ background: #f0f0f0; padding: 10px; border-radius: 5px; margin: 20px; }}
                .qr {{ margin: 20px; }}
                .instruction {{ margin-top: 30px; text-align: left; display: inline-block; }}
            </style>
        </head>
        <body>
            <h1>📱 Доступ к сайту с телефона</h1>
            
            <div class="url">
                <h3>Ссылка для доступа:</h3>
                <input type="text" value="{url}" id="url" readonly style="width: 80%; padding: 10px;">
                <button onclick="copyUrl()">Копировать</button>
            </div>
            
            <div class="qr">
                <h3>Отсканируйте QR-код:</h3>
                <div id="qrcode"></div>
            </div>
            
            <div class="instruction">
                <h3>📋 Инструкция:</h3>
                <ol>
                    <li>Убедитесь, что телефон в той же Wi-Fi сети</li>
                    <li>Откройте камеру и наведите на QR-код</li>
                    <li>Или введите ссылку в браузере телефона</li>
                </ol>
            </div>
            
            <script src="https://cdn.jsdelivr.net/npm/qrcode@1.5.3/build/qrcode.min.js"></script>
            <script>
                // Генерация QR-кода
                QRCode.toCanvas(
                    document.getElementById('qrcode'),
                    "{url}",
                    {{ width: 200 }},
                    function (error) {{
                        if (error) console.error(error);
                    }}
                );
                
                function copyUrl() {{
                    const input = document.getElementById('url');
                    input.select();
                    document.execCommand('copy');
                    alert('Ссылка скопирована!');
                }}
            </script>
        </body>
        </html>
        '''
        
        self.send_response(200)
        self.send_header('Content-Type', 'text/html; charset=utf-8')
        self.send_cors_headers()
        self.send_header('Content-Length', str(len(html.encode('utf-8'))))
        self.end_headers()
        self.wfile.write(html.encode('utf-8'))
    
    def send_cors_headers(self):
        """Добавление CORS заголовков для всех устройств"""
        self.send_header('Access-Control-Allow-Origin', '*')
        self.send_header('Access-Control-Allow-Headers', 'Content-Type,Authorization,X-Requested-With')
        self.send_header('Access-Control-Allow-Methods', 'GET,POST,PUT,DELETE,OPTIONS,PATCH')
        self.send_header('Access-Control-Allow-Credentials', 'true')
        self.send_header('Access-Control-Max-Age', '86400')
    
    # === API ЭНДПОИНТЫ ===
    
    def handle_api_get(self, path):
        if path == '/api/health':
            self.handle_health()
        elif path == '/api/network':
            self.handle_network_status()
        elif path == '/api/services':
            self.handle_get_services()
        elif path == '/api/verify-token':
            self.handle_verify_token()
        elif path == '/api/profile':
            self.handle_get_profile()
        elif path == '/api/my-requests':
            self.handle_get_my_requests()
        elif path == '/api/admin/stats':
            self.handle_admin_stats()
        elif path == '/api/admin/users':
            self.handle_admin_users()
        elif path == '/api/admin/requests':
            self.handle_admin_requests()
        elif path == '/api/admin/services':
            self.handle_admin_get_services()
        elif path == '/api/admin/portfolio':
            self.handle_admin_get_portfolio()
        else:
            self.send_error(404, "API endpoint not found")
    
    def handle_api_post(self, path):
        content_length = int(self.headers['Content-Length'])
        post_data = self.rfile.read(content_length)
        
        try:
            data = json.loads(post_data.decode('utf-8'))
        except:
            data = {}
        
        if path == '/api/register':
            self.handle_register(data)
        elif path == '/api/login':
            self.handle_login(data)
        elif path == '/api/requests':
            self.handle_create_request(data)
        elif path == '/api/admin/services':
            self.handle_admin_create_service(data)
        elif path == '/api/admin/portfolio':
            self.handle_admin_create_portfolio(data)
        else:
            self.send_error(404, "API endpoint not found")
    
    def handle_api_put(self, path):
        content_length = int(self.headers['Content-Length'])
        put_data = self.rfile.read(content_length)
        
        try:
            data = json.loads(put_data.decode('utf-8'))
        except:
            data = {}
        
        if path == '/api/profile':
            self.handle_update_profile(data)
        elif path.startswith('/api/admin/requests/'):
            request_id = path.split('/')[-1]
            if request_id.endswith('/status'):
                request_id = request_id.replace('/status', '')
                self.handle_admin_update_request_status(request_id, data)
        else:
            self.send_error(404, "API endpoint not found")
    
    def handle_api_delete(self, path):
        if path.startswith('/api/admin/services/'):
            service_id = path.split('/')[-1]
            self.handle_admin_delete_service(service_id)
        elif path.startswith('/api/admin/portfolio/'):
            portfolio_id = path.split('/')[-1]
            self.handle_admin_delete_portfolio(portfolio_id)
        else:
            self.send_error(404, "API endpoint not found")
    
    # === ОСНОВНЫЕ API ФУНКЦИИ ===
    
    def handle_health(self):
        response = {
            'status': 'healthy',
            'timestamp': datetime.now().isoformat(),
            'service': 'СБ-Сервис API',
            'database': 'SQLite',
            'uptime': int(time.time() - self.server.start_time)
        }
        self.send_json_response(200, response)
    
    def handle_network_status(self):
        response = {
            'local_ip': get_local_ip(),
            'hostname': socket.gethostname(),
            'port': self.server.server_port,
            'accessible': True,
            'timestamp': datetime.now().isoformat()
        }
        self.send_json_response(200, response)
    
    def get_user_from_token(self):
        """Получение пользователя из JWT токена"""
        auth_header = self.headers.get('Authorization')
        if not auth_header or not auth_header.startswith('Bearer '):
            return None
        
        token = auth_header.split(' ')[1]
        try:
            payload = jwt.decode(token, SECRET_KEY, algorithms=['HS256'])
            return payload
        except:
            return None
    
    def handle_verify_token(self):
        user = self.get_user_from_token()
        if user:
            self.send_json_response(200, {'valid': True, 'user': user})
        else:
            self.send_error_response(401, 'Неверный токен')
    
    def handle_get_profile(self):
        user = self.get_user_from_token()
        if not user:
            self.send_error_response(401, 'Требуется авторизация')
            return
        
        conn = sqlite3.connect(DATABASE_FILE)
        cursor = conn.cursor()
        cursor.execute(
            "SELECT id, name, email, phone, role, created_at FROM users WHERE id = ?",
            (user['id'],)
        )
        row = cursor.fetchone()
        conn.close()
        
        if row:
            profile = {
                'id': row[0],
                'name': row[1],
                'email': row[2],
                'phone': row[3],
                'role': row[4],
                'created_at': row[5]
            }
            self.send_json_response(200, {'user': profile})
        else:
            self.send_error_response(404, 'Пользователь не найден')
    
    def handle_update_profile(self, data):
        user = self.get_user_from_token()
        if not user:
            self.send_error_response(401, 'Требуется авторизация')
            return
        
        conn = sqlite3.connect(DATABASE_FILE)
        cursor = conn.cursor()
        cursor.execute(
            "UPDATE users SET name = ?, phone = ? WHERE id = ?",
            (data.get('name'), data.get('phone'), user['id'])
        )
        conn.commit()
        conn.close()
        
        self.send_json_response(200, {'message': 'Профиль обновлен'})
    
    def handle_register(self, data):
        required = ['email', 'password', 'name']
        for field in required:
            if field not in data:
                self.send_error_response(400, f'Необходимо указать {field}')
                return
        
        if not re.match(r'^[^@]+@[^@]+\.[^@]+$', data['email']):
            self.send_error_response(400, 'Некорректный email')
            return
        
        try:
            conn = sqlite3.connect(DATABASE_FILE)
            cursor = conn.cursor()
            
            # Проверяем, существует ли пользователь
            cursor.execute("SELECT id FROM users WHERE email = ?", (data['email'],))
            if cursor.fetchone():
                conn.close()
                self.send_error_response(400, 'Пользователь с таким email уже существует')
                return
            
            # Хэшируем пароль
            hashed_password = bcrypt.hashpw(data['password'].encode(), bcrypt.gensalt())
            
            # Создаем пользователя
            cursor.execute(
                "INSERT INTO users (name, email, phone, password) VALUES (?, ?, ?, ?)",
                (data['name'], data['email'], data.get('phone', ''), hashed_password)
            )
            
            user_id = cursor.lastrowid
            
            # Генерируем JWT токен
            token = jwt.encode(
                {
                    'id': user_id,
                    'email': data['email'],
                    'name': data['name'],
                    'role': 'user'
                },
                SECRET_KEY,
                algorithm='HS256'
            )
            
            conn.commit()
            conn.close()
            
            response = {
                'message': 'Регистрация успешна',
                'user': {
                    'id': user_id,
                    'email': data['email'],
                    'name': data['name'],
                    'phone': data.get('phone', ''),
                    'role': 'user'
                },
                'access_token': token
            }
            self.send_json_response(201, response)
            
        except Exception as e:
            self.send_error_response(500, f'Ошибка сервера: {str(e)}')
    
    def handle_login(self, data):
        if 'email' not in data or 'password' not in data:
            self.send_error_response(400, 'Необходимо указать email и пароль')
            return
        
        try:
            conn = sqlite3.connect(DATABASE_FILE)
            cursor = conn.cursor()
            cursor.execute(
                "SELECT id, name, email, phone, password, role FROM users WHERE email = ?",
                (data['email'],)
            )
            row = cursor.fetchone()
            conn.close()
            
            if not row:
                self.send_error_response(401, 'Неверный email или пароль')
                return
            
            user_id, name, email, phone, hashed_password, role = row
            
            # Проверяем пароль
            if not bcrypt.checkpw(data['password'].encode(), hashed_password):
                self.send_error_response(401, 'Неверный email или пароль')
                return
            
            # Генерируем JWT токен
            token = jwt.encode(
                {
                    'id': user_id,
                    'email': email,
                    'name': name,
                    'role': role
                },
                SECRET_KEY,
                algorithm='HS256'
            )
            
            response = {
                'message': 'Вход выполнен успешно',
                'user': {
                    'id': user_id,
                    'email': email,
                    'name': name,
                    'phone': phone,
                    'role': role
                },
                'access_token': token
            }
            self.send_json_response(200, response)
            
        except Exception as e:
            self.send_error_response(500, f'Ошибка сервера: {str(e)}')
    
    def handle_create_request(self, data):
        user = self.get_user_from_token()
        if not user:
            self.send_error_response(401, 'Требуется авторизация')
            return
        
        required = ['name', 'phone', 'service_type']
        for field in required:
            if field not in data:
                self.send_error_response(400, f'Необходимо указать {field}')
                return
        
        try:
            conn = sqlite3.connect(DATABASE_FILE)
            cursor = conn.cursor()
            
            cursor.execute('''
                INSERT INTO requests (user_id, name, phone, email, service_type, description, city, address)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            ''', (
                user['id'],
                data['name'],
                data['phone'],
                data.get('email', ''),
                data['service_type'],
                data.get('description', ''),
                data.get('city', ''),
                data.get('address', '')
            ))
            
            request_id = cursor.lastrowid
            conn.commit()
            conn.close()
            
            response = {
                'message': 'Заявка успешно создана',
                'request_id': request_id
            }
            self.send_json_response(201, response)
            
        except Exception as e:
            self.send_error_response(500, f'Ошибка создания заявки: {str(e)}')
    
    def handle_get_my_requests(self):
        user = self.get_user_from_token()
        if not user:
            self.send_error_response(401, 'Требуется авторизация')
            return
        
        try:
            conn = sqlite3.connect(DATABASE_FILE)
            cursor = conn.cursor()
            cursor.execute(
                "SELECT * FROM requests WHERE user_id = ? ORDER BY created_at DESC",
                (user['id'],)
            )
            rows = cursor.fetchall()
            conn.close()
            
            # Получаем названия колонок
            column_names = [description[0] for description in cursor.description]
            requests = []
            
            for row in rows:
                request_dict = {}
                for i, value in enumerate(row):
                    request_dict[column_names[i]] = value
                requests.append(request_dict)
            
            self.send_json_response(200, {'requests': requests})
            
        except Exception as e:
            self.send_error_response(500, f'Ошибка сервера: {str(e)}')
    
    def handle_get_services(self):
        try:
            conn = sqlite3.connect(DATABASE_FILE)
            cursor = conn.cursor()
            cursor.execute("SELECT * FROM services WHERE is_active = 1")
            rows = cursor.fetchall()
            conn.close()
            
            column_names = [description[0] for description in cursor.description]
            services = []
            
            for row in rows:
                service_dict = {}
                for i, value in enumerate(row):
                    service_dict[column_names[i]] = value
                services.append(service_dict)
            
            self.send_json_response(200, {'services': services})
            
        except Exception as e:
            self.send_error_response(500, f'Ошибка сервера: {str(e)}')
    
    # === АДМИН API ===
    
    def check_admin(self):
        """Проверка прав администратора"""
        user = self.get_user_from_token()
        if not user:
            return False
        return user.get('role') == 'admin'
    
    def handle_admin_stats(self):
        if not self.check_admin():
            self.send_error_response(403, 'Доступ запрещен')
            return
        
        try:
            conn = sqlite3.connect(DATABASE_FILE)
            cursor = conn.cursor()
            
            stats = {}
            
            # Общее количество пользователей
            cursor.execute("SELECT COUNT(*) FROM users")
            stats['total_users'] = cursor.fetchone()[0]
            
            # Количество заявок по статусам
            cursor.execute("SELECT status, COUNT(*) FROM requests GROUP BY status")
            status_counts = cursor.fetchall()
            for status, count in status_counts:
                if status == 'new':
                    stats['new_requests'] = count
                elif status == 'in_progress':
                    stats['in_progress_requests'] = count
                elif status == 'completed':
                    stats['completed_requests'] = count
                elif status == 'cancelled':
                    stats['cancelled_requests'] = count
            
            # Последние заявки
            cursor.execute('''
                SELECT r.*, u.name as user_name 
                FROM requests r 
                LEFT JOIN users u ON r.user_id = u.id 
                ORDER BY r.created_at DESC LIMIT 5
            ''')
            
            # Остальные функции аналогично...
            
            conn.close()
            
            self.send_json_response(200, {'stats': stats})
            
        except Exception as e:
            self.send_error_response(500, f'Ошибка сервера: {str(e)}')
    
    def handle_admin_users(self):
        if not self.check_admin():
            self.send_error_response(403, 'Доступ запрещен')
            return
        
        try:
            conn = sqlite3.connect(DATABASE_FILE)
            cursor = conn.cursor()
            
            # Получаем параметры запроса
            parsed_path = urlparse(self.path)
            query_params = parse_qs(parsed_path.query)
            search = query_params.get('search', [''])[0]
            
            if search:
                cursor.execute('''
                    SELECT id, name, email, phone, role, created_at 
                    FROM users 
                    WHERE name LIKE ? OR email LIKE ? OR phone LIKE ?
                    ORDER BY created_at DESC
                ''', (f'%{search}%', f'%{search}%', f'%{search}%'))
            else:
                cursor.execute('''
                    SELECT id, name, email, phone, role, created_at 
                    FROM users 
                    ORDER BY created_at DESC
                ''')
            
            rows = cursor.fetchall()
            conn.close()
            
            users = []
            for row in rows:
                users.append({
                    'id': row[0],
                    'name': row[1],
                    'email': row[2],
                    'phone': row[3],
                    'role': row[4],
                    'created_at': row[5]
                })
            
            self.send_json_response(200, {'users': users})
            
        except Exception as e:
            self.send_error_response(500, f'Ошибка сервера: {str(e)}')
    
    def handle_admin_requests(self):
        if not self.check_admin():
            self.send_error_response(403, 'Доступ запрещен')
            return
        
        try:
            conn = sqlite3.connect(DATABASE_FILE)
            cursor = conn.cursor()
            
            parsed_path = urlparse(self.path)
            query_params = parse_qs(parsed_path.query)
            status = query_params.get('status', [''])[0]
            
            if status:
                cursor.execute('''
                    SELECT r.*, u.name as user_name, u.email as user_email 
                    FROM requests r 
                    LEFT JOIN users u ON r.user_id = u.id 
                    WHERE r.status = ?
                    ORDER BY r.created_at DESC
                ''', (status,))
            else:
                cursor.execute('''
                    SELECT r.*, u.name as user_name, u.email as user_email 
                    FROM requests r 
                    LEFT JOIN users u ON r.user_id = u.id 
                    ORDER BY r.created_at DESC
                ''')
            
            rows = cursor.fetchall()
            conn.close()
            
            column_names = [description[0] for description in cursor.description]
            requests = []
            
            for row in rows:
                request_dict = {}
                for i, value in enumerate(row):
                    request_dict[column_names[i]] = value
                requests.append(request_dict)
            
            self.send_json_response(200, {'requests': requests})
            
        except Exception as e:
            self.send_error_response(500, f'Ошибка сервера: {str(e)}')
    
    def handle_admin_update_request_status(self, request_id, data):
        if not self.check_admin():
            self.send_error_response(403, 'Доступ запрещен')
            return
        
        if 'status' not in data:
            self.send_error_response(400, 'Необходимо указать статус')
            return
        
        try:
            conn = sqlite3.connect(DATABASE_FILE)
            cursor = conn.cursor()
            cursor.execute(
                "UPDATE requests SET status = ? WHERE id = ?",
                (data['status'], request_id)
            )
            conn.commit()
            conn.close()
            
            self.send_json_response(200, {'message': 'Статус заявки обновлен'})
            
        except Exception as e:
            self.send_error_response(500, f'Ошибка сервера: {str(e)}')
    
    def handle_admin_get_services(self):
        if not self.check_admin():
            self.send_error_response(403, 'Доступ запрещен')
            return
        
        try:
            conn = sqlite3.connect(DATABASE_FILE)
            cursor = conn.cursor()
            cursor.execute("SELECT * FROM services ORDER BY id DESC")
            rows = cursor.fetchall()
            conn.close()
            
            column_names = [description[0] for description in cursor.description]
            services = []
            
            for row in rows:
                service_dict = {}
                for i, value in enumerate(row):
                    service_dict[column_names[i]] = value
                services.append(service_dict)
            
            self.send_json_response(200, {'services': services})
            
        except Exception as e:
            self.send_error_response(500, f'Ошибка сервера: {str(e)}')
    
    def handle_admin_create_service(self, data):
        if not self.check_admin():
            self.send_error_response(403, 'Доступ запрещен')
            return
        
        if 'name' not in data:
            self.send_error_response(400, 'Необходимо указать название услуги')
            return
        
        try:
            conn = sqlite3.connect(DATABASE_FILE)
            cursor = conn.cursor()
            cursor.execute('''
                INSERT INTO services (name, description, price, category)
                VALUES (?, ?, ?, ?)
            ''', (
                data['name'],
                data.get('description', ''),
                data.get('price', ''),
                data.get('category', '')
            ))
            
            service_id = cursor.lastrowid
            conn.commit()
            conn.close()
            
            self.send_json_response(201, {
                'message': 'Услуга создана',
                'id': service_id
            })
            
        except Exception as e:
            self.send_error_response(500, f'Ошибка сервера: {str(e)}')
    
    def handle_admin_delete_service(self, service_id):
        if not self.check_admin():
            self.send_error_response(403, 'Доступ запрещен')
            return
        
        try:
            conn = sqlite3.connect(DATABASE_FILE)
            cursor = conn.cursor()
            cursor.execute("DELETE FROM services WHERE id = ?", (service_id,))
            conn.commit()
            conn.close()
            
            self.send_json_response(200, {'message': 'Услуга удалена'})
            
        except Exception as e:
            self.send_error_response(500, f'Ошибка сервера: {str(e)}')
    
    def handle_admin_get_portfolio(self):
        if not self.check_admin():
            self.send_error_response(403, 'Доступ запрещен')
            return
        
        try:
            conn = sqlite3.connect(DATABASE_FILE)
            cursor = conn.cursor()
            cursor.execute("SELECT * FROM portfolio ORDER BY id DESC")
            rows = cursor.fetchall()
            conn.close()
            
            column_names = [description[0] for description in cursor.description]
            portfolio = []
            
            for row in rows:
                item_dict = {}
                for i, value in enumerate(row):
                    item_dict[column_names[i]] = value
                portfolio.append(item_dict)
            
            self.send_json_response(200, {'portfolio': portfolio})
            
        except Exception as e:
            self.send_error_response(500, f'Ошибка сервера: {str(e)}')
    
    def handle_admin_create_portfolio(self, data):
        if not self.check_admin():
            self.send_error_response(403, 'Доступ запрещен')
            return
        
        if 'title' not in data:
            self.send_error_response(400, 'Необходимо указать название проекта')
            return
        
        try:
            conn = sqlite3.connect(DATABASE_FILE)
            cursor = conn.cursor()
            cursor.execute('''
                INSERT INTO portfolio (title, description, image_url, tags, details)
                VALUES (?, ?, ?, ?, ?)
            ''', (
                data['title'],
                data.get('description', ''),
                data.get('image_url', ''),
                data.get('tags', ''),
                data.get('details', '')
            ))
            
            portfolio_id = cursor.lastrowid
            conn.commit()
            conn.close()
            
            self.send_json_response(201, {
                'message': 'Проект создан',
                'id': portfolio_id
            })
            
        except Exception as e:
            self.send_error_response(500, f'Ошибка сервера: {str(e)}')
    
    def handle_admin_delete_portfolio(self, portfolio_id):
        if not self.check_admin():
            self.send_error_response(403, 'Доступ запрещен')
            return
        
        try:
            conn = sqlite3.connect(DATABASE_FILE)
            cursor = conn.cursor()
            cursor.execute("DELETE FROM portfolio WHERE id = ?", (portfolio_id,))
            conn.commit()
            conn.close()
            
            self.send_json_response(200, {'message': 'Проект удален'})
            
        except Exception as e:
            self.send_error_response(500, f'Ошибка сервера: {str(e)}')
    
    def send_json_response(self, status_code, data):
        self.send_response(status_code)
        self.send_cors_headers()
        self.send_header('Content-Type', 'application/json; charset=utf-8')
        self.end_headers()
        self.wfile.write(json.dumps(data, ensure_ascii=False, indent=2).encode('utf-8'))
    
    def send_error_response(self, status_code, message):
        self.send_json_response(status_code, {'error': message})

def get_local_ip():
    """Получение локального IP адреса"""
    try:
        s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        s.connect(("8.8.8.8", 80))
        ip = s.getsockname()[0]
        s.close()
        return ip
    except:
        return "127.0.0.1"

def get_available_port(start_port=5001, max_attempts=100):
    """Поиск свободного порта"""
    for port in range(start_port, start_port + max_attempts):
        try:
            with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as sock:
                sock.bind(('', port))
                return port
        except OSError:
            continue
    return start_port

def open_browser(url):
    """Открытие браузера"""
    try:
        webbrowser.open(url)
        print(f"🌐 Браузер открыт: {url}")
    except:
        print("⚠️  Не удалось открыть браузер автоматически")

def monitor_activity(server):
    """Мониторинг активности сервера"""
    while True:
        time.sleep(60)
        inactive_time = time.time() - UniversalServerHandler.last_request_time
        if inactive_time > 300:
            print(f"⚠️  Сервер неактивен {int(inactive_time/60)} минут")

def run_server():
    """Запуск улучшенного сервера"""
    
    # Инициализация базы данных
    UniversalServerHandler.init_database()
    
    # Ищем свободный порт
    port = get_available_port(5001)
    local_ip = get_local_ip()
    
    server_address = ('', port)
    
    try:
        httpd = http.server.HTTPServer(server_address, UniversalServerHandler)
        httpd.server_port = port
        httpd.start_time = time.time()
        
        print("=" * 60)
        print("🚀 УНИВЕРСАЛЬНЫЙ СЕРВЕР ДЛЯ СБ-СЕРВИС")
        print("=" * 60)
        print("\n🌐 ДОСТУПНЫЕ АДРЕСА:")
        print(f"   На этом компьютере:")
        print(f"   • http://localhost:{port}")
        print(f"   • http://127.0.0.1:{port}")
        
        print(f"\n   В локальной сети (Wi-Fi):")
        print(f"   • http://{local_ip}:{port}")
        
        print(f"\n📱 ДЛЯ ДОСТУПА С ТЕЛЕФОНА:")
        print(f"   1. Убедитесь, что телефон в той же Wi-Fi сети")
        print(f"   2. В браузере телефона откройте:")
        print(f"      http://{local_ip}:{port}")
        print(f"   3. Или отсканируйте QR-код:")
        print(f"      http://{local_ip}:{port}/qr-code")
        
        print(f"\n🔑 ТЕСТОВЫЕ ПОЛЬЗОВАТЕЛИ:")
        print(f"   👑 Админ: admin@sb-service.ru / admin123")
        print(f"   👤 Для регистрации используйте форму на сайте")
        
        print(f"\n🛠  ПОРТ: {port} | IP: {local_ip}")
        print("=" * 60)
        
        monitor_thread = threading.Thread(target=monitor_activity, args=(httpd,), daemon=True)
        monitor_thread.start()
        
        open_browser(f"http://localhost:{port}")
        
        print("🎯 Сервер запущен. Нажмите CTRL+C для остановки")
        print("-" * 60)
        
        httpd.serve_forever()
        
    except KeyboardInterrupt:
        print("\n\n👋 Сервер остановлен пользователем")
        print(f"⏱  Время работы: {int(time.time() - httpd.start_time)} секунд")
    except Exception as e:
        print(f"\n❌ Ошибка запуска сервера: {e}")
        print("Попробуйте другой порт:")
        print("  python server.py --port 8080")
    finally:
        if 'httpd' in locals():
            httpd.server_close()

if __name__ == '__main__':
    run_server()