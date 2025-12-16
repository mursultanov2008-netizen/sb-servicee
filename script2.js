const API_URL = 'http://localhost:5001/api';
let currentUser = null;

// Проверка авторизации при загрузке страницы
async function checkAuth() {
    const token = localStorage.getItem('token');
    
    if (token) {
        try {
            const response = await fetch(`${API_URL}/verify-token`, {
                headers: {
                    'Authorization': `Bearer ${token}`
                }
            });
            
            if (response.ok) {
                // Токен валиден, получаем данные пользователя
                const userResponse = await fetch(`${API_URL}/profile`, {
                    headers: {
                        'Authorization': `Bearer ${token}`
                    }
                });
                
                if (userResponse.ok) {
                    const data = await userResponse.json();
                    currentUser = data.user;
                    updateAuthUI();
                } else {
                    // Не удалось получить профиль
                    localStorage.removeItem('token');
                }
            } else {
                // Токен невалиден
                localStorage.removeItem('token');
            }
        } catch (error) {
            console.error('Ошибка проверки авторизации:', error);
        }
    }
}
// Обновление UI в зависимости от авторизации
function updateAuthUI() {
    const authNavItem = document.getElementById('authNavItem');
    const userNavItem = document.getElementById('userNavItem');
    const userName = document.getElementById('userName');
    const adminLink = document.getElementById('adminLink');
    
    if (currentUser) {
        authNavItem.style.display = 'none';
        userNavItem.style.display = 'flex';
        userName.textContent = currentUser.name;
        
        // Показываем ссылку на админ-панель для администраторов
        if (currentUser.role === 'admin') {
            adminLink.style.display = 'block';
        } else {
            adminLink.style.display = 'none';
        }
    } else {
        authNavItem.style.display = 'flex';
        userNavItem.style.display = 'none';
    }
}

// Переключение вкладок авторизации
function switchAuthTab(tab) {
    document.querySelectorAll('.auth-tab').forEach(btn => {
        btn.classList.remove('active');
    });
    
    document.querySelectorAll('.auth-form').forEach(form => {
        form.style.display = 'none';
    });
    
    event.target.classList.add('active');
    document.getElementById(`${tab}Form`).style.display = 'block';
}

// Регистрация
async function register() {
    const name = document.getElementById('registerName').value;
    const email = document.getElementById('registerEmail').value;
    const phone = document.getElementById('registerPhone').value;
    const password = document.getElementById('registerPassword').value;
    const passwordConfirm = document.getElementById('registerPasswordConfirm').value;
    
    if (password !== passwordConfirm) {
        showMessage('Пароли не совпадают', 'error');
        return;
    }
    
    if (password.length < 6) {
        showMessage('Пароль должен быть не менее 6 символов', 'error');
        return;
    }
    
    try {
        const response = await fetch(`${API_URL}/register`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({
                name,
                email,
                phone,
                password
            })
        });
        
        const data = await response.json();
        
        if (response.ok) {
            localStorage.setItem('token', data.access_token);
            currentUser = data.user;
            updateAuthUI();
            closeModal();
            showMessage('Регистрация успешна!', 'success');
        } else {
            showMessage(data.error || 'Ошибка регистрации', 'error');
        }
    } catch (error) {
        console.error('Ошибка регистрации:', error);
        showMessage('Ошибка соединения с сервером', 'error');
    }
}

// Вход
async function login() {
    const email = document.getElementById('loginEmail').value;
    const password = document.getElementById('loginPassword').value;
    
    try {
        const response = await fetch(`${API_URL}/login`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({
                email,
                password
            })
        });
        
        const data = await response.json();
        
        if (response.ok) {
            localStorage.setItem('token', data.access_token);
            currentUser = data.user;
            updateAuthUI();
            closeModal();
            showMessage('Вход выполнен успешно!', 'success');
        } else {
            showMessage(data.error || 'Ошибка входа', 'error');
        }
    } catch (error) {
        console.error('Ошибка входа:', error);
        showMessage('Ошибка соединения с сервером', 'error');
    }
}

// Выход
function logout() {
    localStorage.removeItem('token');
    currentUser = null;
    updateAuthUI();
    showMessage('Вы вышли из системы', 'success');
}

// Отправка заявки
async function submitRequest() {
    if (!currentUser) {
        openModal('auth');
        showMessage('Для отправки заявки необходимо войти в систему', 'info');
        return;
    }
    
    const name = document.getElementById('requestName').value;
    const phone = document.getElementById('requestPhone').value;
    const email = document.getElementById('requestEmail').value || currentUser.email;
    const serviceType = document.getElementById('requestServiceType').value;
    const description = document.getElementById('requestDescription').value;
    
    try {
        const response = await fetch(`${API_URL}/requests`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
                'Authorization': `Bearer ${localStorage.getItem('token')}`
            },
            body: JSON.stringify({
                name,
                phone,
                email,
                service_type: serviceType,
                description
            })
        });
        
        const data = await response.json();
        
        if (response.ok) {
            showMessage('Заявка успешно отправлена! Мы свяжемся с вами в ближайшее время.', 'success');
            document.getElementById('mainForm').reset();
        } else {
            showMessage(data.error || 'Ошибка отправки заявки', 'error');
        }
    } catch (error) {
        console.error('Ошибка отправки заявки:', error);
        showMessage('Ошибка соединения с сервером', 'error');
    }
}

// Показать профиль
async function showProfile() {
    if (!currentUser) {
        openModal('auth');
        return;
    }
    
    document.getElementById('profileName').textContent = currentUser.name;
    document.getElementById('profileEmail').textContent = currentUser.email;
    document.getElementById('profilePhone').textContent = currentUser.phone || 'Не указан';
    document.getElementById('profileRole').textContent = currentUser.role === 'admin' ? 'Администратор' : 'Пользователь';
    document.getElementById('profileCreatedAt').textContent = new Date(currentUser.created_at).toLocaleDateString('ru-RU');
    
    openModal('profile');
}

// Редактировать профиль
function editProfile() {
    document.getElementById('profileContent').style.display = 'none';
    document.getElementById('editProfileForm').style.display = 'block';
    
    document.getElementById('editProfileName').value = currentUser.name;
    document.getElementById('editProfilePhone').value = currentUser.phone || '';
}

// Отмена редактирования профиля
function cancelEditProfile() {
    document.getElementById('profileContent').style.display = 'block';
    document.getElementById('editProfileForm').style.display = 'none';
}

// Обновить профиль
async function updateProfile() {
    const name = document.getElementById('editProfileName').value;
    const phone = document.getElementById('editProfilePhone').value;
    
    try {
        const response = await fetch(`${API_URL}/profile`, {
            method: 'PUT',
            headers: {
                'Content-Type': 'application/json',
                'Authorization': `Bearer ${localStorage.getItem('token')}`
            },
            body: JSON.stringify({
                name,
                phone
            })
        });
        
        const data = await response.json();
        
        if (response.ok) {
            currentUser = data.user;
            updateAuthUI();
            cancelEditProfile();
            showProfile();
            showMessage('Профиль обновлен', 'success');
        } else {
            showMessage(data.error || 'Ошибка обновления профиля', 'error');
        }
    } catch (error) {
        console.error('Ошибка обновления профиля:', error);
        showMessage('Ошибка соединения с сервером', 'error');
    }
}

// Показать мои заявки
async function showMyRequests() {
    if (!currentUser) {
        openModal('auth');
        return;
    }
    
    try {
        const response = await fetch(`${API_URL}/my-requests`, {
            headers: {
                'Authorization': `Bearer ${localStorage.getItem('token')}`
            }
        });
        
        const data = await response.json();
        const requestsList = document.getElementById('myRequestsList');
        
        if (response.ok && data.requests.length > 0) {
            let html = '<div class="requests-grid">';
            
            data.requests.forEach(request => {
                const statusText = {
                    'new': 'Новая',
                    'in_progress': 'В работе',
                    'completed': 'Завершена',
                    'cancelled': 'Отменена'
                }[request.status] || request.status;
                
                const serviceText = {
                    'domofon': 'Домофоны',
                    'video': 'Видеонаблюдение',
                    'shlagbaum': 'Шлагбаумы',
                    'consult': 'Консультация'
                }[request.service_type] || request.service_type;
                
                html += `
                <div class="request-card">
                    <div class="request-header">
                        <h4>${serviceText}</h4>
                        <span class="request-status status-${request.status}">${statusText}</span>
                    </div>
                    <div class="request-body">
                        <p><strong>Дата:</strong> ${new Date(request.created_at).toLocaleDateString('ru-RU')}</p>
                        ${request.description ? `<p><strong>Описание:</strong> ${request.description}</p>` : ''}
                    </div>
                </div>
                `;
            });
            
            html += '</div>';
            requestsList.innerHTML = html;
        } else {
            requestsList.innerHTML = '<p>У вас пока нет заявок</p>';
        }
        
        openModal('myRequests');
    } catch (error) {
        console.error('Ошибка загрузки заявок:', error);
        document.getElementById('myRequestsList').innerHTML = '<p>Ошибка загрузки заявок</p>';
    }
}

// АДМИН ПАНЕЛЬ

// Показать админ-панель
function showAdminPanel() {
    if (!currentUser || currentUser.role !== 'admin') {
        showMessage('Доступ запрещен', 'error');
        return;
    }
    
    loadAdminStats();
    openModal('admin');
}

// Переключение вкладок админ-панели
function switchAdminTab(tabName) {
    // Скрыть все вкладки
    document.querySelectorAll('.admin-tab-content').forEach(tab => {
        tab.style.display = 'none';
    });
    
    // Убрать активный класс у всех кнопок
    document.querySelectorAll('.admin-tab').forEach(btn => {
        btn.classList.remove('active');
    });
    
    // Показать выбранную вкладку
    document.getElementById(`admin${tabName.charAt(0).toUpperCase() + tabName.slice(1)}`).style.display = 'block';
    
    // Добавить активный класс к выбранной кнопке
    event.target.classList.add('active');
    
    // Загрузить данные для вкладки
    switch (tabName) {
        case 'stats':
            loadAdminStats();
            break;
        case 'users':
            loadAllUsers();
            break;
        case 'requests':
            loadAllRequests();
            break;
        case 'services':
            loadAllServices();
            break;
        case 'portfolio':
            loadAllPortfolio();
            break;
    }
}

// Загрузка статистики для админ-панели
async function loadAdminStats() {
    try {
        const response = await fetch(`${API_URL}/admin/stats`, {
            headers: {
                'Authorization': `Bearer ${localStorage.getItem('token')}`
            }
        });
        
        if (response.ok) {
            const data = await response.json();
            
            // Обновляем статистику
            document.getElementById('totalUsers').textContent = data.stats.total_users;
            document.getElementById('newRequests').textContent = data.stats.new_requests;
            document.getElementById('inProgressRequests').textContent = data.stats.in_progress_requests;
            document.getElementById('completedRequests').textContent = data.stats.completed_requests;
        }
    } catch (error) {
        console.error('Ошибка загрузки статистики:', error);
    }
}

// Данные для географии обслуживания
const geographyData = {
    moscow: [
        { id: 'cao', name: 'ЦАО', info: 'Центральный административный округ. Работаем во всех районах центра Москвы. Среднее время выезда мастера: 1-2 часа.' },
        { id: 'sao', name: 'САО', info: 'Северный административный округ. Обслуживаем жилые комплексы и бизнес-центры. Более 200 объектов установлено.' },
        { id: 'svao', name: 'СВАО', info: 'Северо-Восточный округ. Работаем с ТСЖ, ЖСК, управляющими компаниями. Установлено более 150 систем.' },
        { id: 'vao', name: 'ВАО', info: 'Восточный административный округ. Полный комплекс услуг по безопасности. Гарантия 36 месяцев.' },
        { id: 'yuao', name: 'ЮАО', info: 'Южный административный округ. Монтаж домофонов, видеонаблюдения, шлагбаумов.' },
        { id: 'yuvao', name: 'ЮВАО', info: 'Юго-Восточный округ. Быстрый выезд мастера. Работаем с современным оборудованием.' },
        { id: 'yuzhao', name: 'ЮЗАО', info: 'Юго-Западный округ. Установка и обслуживание систем безопасности.' },
        { id: 'zao', name: 'ЗАО', info: 'Западный административный округ. Работаем с 1998 года. Более 1000 довольных клиентов.' },
        { id: 'szao', name: 'СЗАО', info: 'Северо-Западный округ. Профессиональный монтаж и сервисное обслуживание.' }
    ],
    region: [
        { id: 'khimki', name: 'Химки', info: 'Работаем в Химках и ближайших населенных пунктах. Установка домофонов, видеонаблюдения, контроль доступа.' },
        { id: 'podolsk', name: 'Подольск', info: 'Обслуживание систем безопасности в Подольске. Быстрый выезд специалистов из Москвы.' },
        { id: 'lyubertsy', name: 'Люберцы', info: 'Монтаж и обслуживание в Люберцах. Работаем с ТСЖ, ЖСК, частными домами.' },
        { id: 'mytishchi', name: 'Мытищи', info: 'Системы безопасности в Мытищах. Современное оборудование, гарантия качества.' },
        { id: 'krasnogorsk', name: 'Красногорск', info: 'Работаем в Красногорске и районе. Установка шлагбаумов, домофонов, видеонаблюдения.' },
        { id: 'odintsovo', name: 'Одинцово', info: 'Обслуживание в Одинцово. Профессиональный подход, качественный сервис.' },
        { id: 'balashikha', name: 'Балашиха', info: 'Системы безопасности в Балашихе. Более 50 объектов установлено.' },
        { id: 'korolev', name: 'Королёв', info: 'Работаем в Королёве. Научный подход к безопасности объектов.' },
        { id: 'domodedovo', name: 'Домодедово', info: 'Обслуживание в Домодедово. Аэропортовая зона - особые требования к безопасности.' }
    ]
};

// Данные для гео-лендингов
const geoLandings = {
    'domofon-moscow': {
        title: 'Домофоны в Москве',
        content: 'Профессиональная установка домофонных систем в любом районе Москвы. Цифровые и аналоговые системы, интеграция с мобильными приложениями, гарантия 36 месяцев.'
    },
    'domofon-khimki': {
        title: 'Домофоны в Химках',
        content: 'Установка и обслуживание домофонов в Химках. Работаем с ТСЖ, ЖСК, частными домами. Быстрый выезд, качественный монтаж.'
    },
    'domofon-podolsk': {
        title: 'Домофоны в Подольске',
        content: 'Монтаж домофонных систем в Подольске. Современное оборудование, профессиональные мастера, доступные цены.'
    }
};

// Анимация счетчиков
function animateCounters() {
    const counters = document.querySelectorAll('.stat-number[data-count]');
    
    counters.forEach(counter => {
        const target = parseInt(counter.getAttribute('data-count'));
        const increment = target / 100;
        let current = 0;
        
        const updateCounter = () => {
            if (current < target) {
                current += increment;
                counter.textContent = Math.ceil(current);
                setTimeout(updateCounter, 20);
            } else {
                counter.textContent = target;
            }
        };
        
        // Запускаем анимацию при попадании в область видимости
        const observer = new IntersectionObserver((entries) => {
            entries.forEach(entry => {
                if (entry.isIntersecting) {
                    updateCounter();
                    observer.unobserve(counter);
                }
            });
        }, { threshold: 0.5 });
        
        observer.observe(counter);
    });
}

// Мобильное меню
function initMobileMenu() {
    const menuBtn = document.getElementById('mobileMenuBtn');
    const navMenu = document.getElementById('navMenu');
    
    if (menuBtn && navMenu) {
        menuBtn.addEventListener('click', () => {
            navMenu.classList.toggle('active');
            menuBtn.innerHTML = navMenu.classList.contains('active') 
                ? '<i class="fas fa-times"></i>' 
                : '<i class="fas fa-bars"></i>';
        });
        
        // Закрытие меню при клике на ссылку
        document.querySelectorAll('.nav-link').forEach(link => {
            link.addEventListener('click', () => {
                navMenu.classList.remove('active');
                menuBtn.innerHTML = '<i class="fas fa-bars"></i>';
            });
        });
    }
}

// Модальные окна
function initModals() {
    const modals = {
        'auth': document.getElementById('modalAuth'),
        'profile': document.getElementById('modalProfile'),
        'myRequests': document.getElementById('modalMyRequests'),
        'admin': document.getElementById('modalAdmin'),
        'call': document.getElementById('modalCall'),
        'calculate': document.getElementById('modalCalculate'),
        'master': document.getElementById('modalMaster')
    };
    
    // Функция открытия модального окна
    window.openModal = function(modalId) {
        if (modals[modalId]) {
            modals[modalId].style.display = 'block';
            document.body.style.overflow = 'hidden';
        }
    };
    
    // Функция закрытия всех модальных окон
    window.closeModal = function() {
        Object.values(modals).forEach(modal => {
            if (modal) {
                modal.style.display = 'none';
            }
        });
        document.body.style.overflow = 'auto';
    };
    
    // Закрытие по клику вне окна
    Object.values(modals).forEach(modal => {
        if (modal) {
            modal.addEventListener('click', (e) => {
                if (e.target === modal) {
                    closeModal();
                }
            });
        }
    });
    
    // Закрытие по ESC
    document.addEventListener('keydown', (e) => {
        if (e.key === 'Escape') {
            closeModal();
        }
    });
    
    // Закрытие по кнопке крестика
    document.querySelectorAll('.modal-close').forEach(closeBtn => {
        closeBtn.addEventListener('click', closeModal);
    });
}

// Инициализация географии
function initGeography() {
    const moscowContainer = document.getElementById('moscow-buttons');
    const regionContainer = document.getElementById('region-buttons');
    const cityInfo = document.getElementById('selectedCityInfo');
    
    // Создаем кнопки для Москвы
    geographyData.moscow.forEach(city => {
        const button = document.createElement('button');
        button.className = 'city-btn';
        button.textContent = city.name;
        button.onclick = () => selectCity(city);
        moscowContainer.appendChild(button);
    });
    
    // Создаем кнопки для области
    geographyData.region.forEach(city => {
        const button = document.createElement('button');
        button.className = 'city-btn';
        button.textContent = city.name;
        button.onclick = () => selectCity(city);
        regionContainer.appendChild(button);
    });
    
    // Функция выбора города
    window.selectCity = function(city) {
        // Убираем активный класс у всех кнопок
        document.querySelectorAll('.city-btn').forEach(btn => {
            btn.classList.remove('active');
        });
        
        // Добавляем активный класс выбранной кнопке
        const activeBtn = [...document.querySelectorAll('.city-btn')].find(btn => 
            btn.textContent === city.name
        );
        if (activeBtn) {
            activeBtn.classList.add('active');
        }
        
        // Показываем информацию о городе
        cityInfo.innerHTML = `
            <h4>${city.name}</h4>
            <p>${city.info}</p>
            <button class="btn btn-small" onclick="openModalForCity('${city.name}')">Заказать услугу в ${city.name}</button>
        `;
    };
    
    // Выбираем первый город по умолчанию
    if (geographyData.moscow.length > 0) {
        selectCity(geographyData.moscow[0]);
    }
}

// Открыть модальное окно для выбранного города
window.openModalForCity = function(cityName) {
    openModal('call');
};

// Показать гео-лендинг
window.showGeoLanding = function(landingId) {
    const landing = geoLandings[landingId];
    if (landing) {
        alert(`Гео-лендинг: ${landing.title}\n\n${landing.content}`);
    }
};

// Обработка форм
function initForms() {
    // Обработка формы вызова мастера
    const callForm = document.getElementById('callForm');
    if (callForm) {
        callForm.addEventListener('submit', function(e) {
            e.preventDefault();
            showMessage('Спасибо! Мы перезвоним вам в течение 15 минут.', 'success');
            this.reset();
            closeModal();
        });
    }

    const masterForm = document.getElementById('masterFrom');
    if (masterForm) {
        masterForm.addEventListener('submit', function(e) {
            e.preventDefault();
            showMessage('скоро приедет мастер');
            this.reset();
            closeModal();
        });
    }
    
    // Обработка формы расчета стоимости
    const calculateForm = document.getElementById('calculateForm');
    if (calculateForm) {
        calculateForm.addEventListener('submit', function(e) {
            e.preventDefault();
            showMessage('Спасибо! Мы рассчитаем стоимость и перезвоним вам.', 'success');
            this.reset();
            closeModal();
        });
    }
}

// Показать сообщение
function showMessage(text, type = 'success') {
    const notification = document.createElement('div');
    notification.className = `notification ${type}`;
    notification.style.cssText = `
        position: fixed;
        top: 20px;
        right: 20px;
        background: ${type === 'success' ? '#10B981' : type === 'error' ? '#EF4444' : '#3B82F6'};
        color: white;
        padding: 15px 20px;
        border-radius: 8px;
        box-shadow: 0 4px 12px rgba(0,0,0,0.15);
        z-index: 3000;
        animation: slideIn 0.3s ease;
        max-width: 400px;
        display: flex;
        align-items: center;
    `;
    
    notification.innerHTML = `
        <i class="fas ${type === 'success' ? 'fa-check-circle' : type === 'error' ? 'fa-exclamation-circle' : 'fa-info-circle'}" style="margin-right: 10px;"></i>
        ${text}
    `;
    
    document.body.appendChild(notification);
    
    // Добавляем стили для анимации
    if (!document.querySelector('#notification-styles')) {
        const style = document.createElement('style');
        style.id = 'notification-styles';
        style.textContent = `
            @keyframes slideIn {
                from {
                    transform: translateX(100%);
                    opacity: 0;
                }
                to {
                    transform: translateX(0);
                    opacity: 1;
                }
            }
        `;
        document.head.appendChild(style);
    }
    
    // Удаляем уведомление через 3 секунды
    setTimeout(() => {
        notification.remove();
    }, 3000);
}

// Плавная прокрутка к секциям
function initSmoothScroll() {
    window.scrollToSection = function(sectionId) {
        const targetElement = document.getElementById(sectionId);
        if (targetElement) {
            const headerHeight = document.querySelector('.header').offsetHeight;
            const targetPosition = targetElement.offsetTop - headerHeight;
            
            window.scrollTo({
                top: targetPosition,
                behavior: 'smooth'
            });
        }
    };
    
    // Обработка всех якорных ссылок
    document.querySelectorAll('a[href^="#"]').forEach(anchor => {
        anchor.addEventListener('click', function(e) {
            const href = this.getAttribute('href');
            if (href === '#' || href === '') return;
            
            const targetId = href.substring(1);
            const targetElement = document.getElementById(targetId);
            
            if (targetElement) {
                e.preventDefault();
                scrollToSection(targetId);
            }
        });
    });
}

// Инициализация при загрузке страницы
document.addEventListener('DOMContentLoaded', async function() {
    console.log('Сайт СБ-Сервис загружен');
    
    // Инициализация всех функций
    initMobileMenu();
    initModals();
    initGeography();
    initForms();
    initSmoothScroll();
    
    // Проверяем авторизацию
    await checkAuth();
    
    // Запуск анимации счетчиков
    setTimeout(animateCounters, 1000);
    
    // Кнопки авторизации
    document.getElementById('loginBtn')?.addEventListener('click', () => openModal('auth'));
    document.getElementById('registerBtn')?.addEventListener('click', () => {
        openModal('auth');
        switchAuthTab('register');
    });
    
    // Добавляем CSS для анимаций
    const style = document.createElement('style');
    style.textContent = `
        @keyframes slideIn {
            from {
                transform: translateX(100%);
                opacity: 0;
            }
            to {
                transform: translateX(0);
                opacity: 1;
            }
        }
        
        .service-card, .portfolio-card, .step, .about-feature, 
        .timeline-item, .equipment-brand, .team-member {
            opacity: 1;
            transform: translateY(0);
        }
    `;
    document.head.appendChild(style);
});

// Загрузка всех пользователей (админ)
async function loadAllUsers() {
    try {
        const response = await fetch(`${API_URL}/admin/users`, {
            headers: {
                'Authorization': `Bearer ${localStorage.getItem('token')}`
            }
        });
        
        if (response.ok) {
            const data = await response.json();
            const usersList = document.getElementById('usersList');
            
            if (data.users.length > 0) {
                let html = '<table class="admin-table"><tr><th>ID</th><th>Имя</th><th>Email</th><th>Телефон</th><th>Роль</th><th>Дата регистрации</th></tr>';
                
                data.users.forEach(user => {
                    html += `
                    <tr>
                        <td>${user.id}</td>
                        <td>${user.name}</td>
                        <td>${user.email}</td>
                        <td>${user.phone || '-'}</td>
                        <td>${user.role}</td>
                        <td>${new Date(user.created_at).toLocaleDateString('ru-RU')}</td>
                    </tr>
                    `;
                });
                
                html += '</table>';
                usersList.innerHTML = html;
            } else {
                usersList.innerHTML = '<p>Пользователи не найдены</p>';
            }
        }
    } catch (error) {
        console.error('Ошибка загрузки пользователей:', error);
    }
}

// Поиск пользователей
async function searchUsers() {
    const search = document.getElementById('userSearch').value;
    
    try {
        const response = await fetch(`${API_URL}/admin/users?search=${encodeURIComponent(search)}`, {
            headers: {
                'Authorization': `Bearer ${localStorage.getItem('token')}`
            }
        });
        
        if (response.ok) {
            const data = await response.json();
            const usersList = document.getElementById('usersList');
            
            // Обновляем список пользователей
            // ... (код для отображения результатов поиска)
        }
    } catch (error) {
        console.error('Ошибка поиска пользователей:', error);
    }
}

// Загрузка всех заявок (админ)
async function loadAllRequests() {
    const status = document.getElementById('requestStatusFilter').value;
    
    try {
        const url = status ? `${API_URL}/admin/requests?status=${status}` : `${API_URL}/admin/requests`;
        const response = await fetch(url, {
            headers: {
                'Authorization': `Bearer ${localStorage.getItem('token')}`
            }
        });
        
        if (response.ok) {
            const data = await response.json();
            const requestsList = document.getElementById('allRequestsList');
            
            if (data.requests.length > 0) {
                let html = '<table class="admin-table"><tr><th>ID</th><th>Имя</th><th>Телефон</th><th>Услуга</th><th>Статус</th><th>Дата</th><th>Действия</th></tr>';
                
                data.requests.forEach(request => {
                    const statusText = {
                        'new': 'Новая',
                        'in_progress': 'В работе',
                        'completed': 'Завершена',
                        'cancelled': 'Отменена'
                    }[request.status] || request.status;
                    
                    html += `
                    <tr>
                        <td>${request.id}</td>
                        <td>${request.name}</td>
                        <td>${request.phone}</td>
                        <td>${request.service_type}</td>
                        <td class="status-${request.status}">${statusText}</td>
                        <td>${new Date(request.created_at).toLocaleDateString('ru-RU')}</td>
                        <td>
                            <button class="btn btn-small" onclick="updateRequestStatus(${request.id}, 'in_progress')">В работу</button>
                            <button class="btn btn-small btn-secondary" onclick="updateRequestStatus(${request.id}, 'completed')">Завершить</button>
                        </td>
                    </tr>
                    `;
                });
                
                html += '</table>';
                requestsList.innerHTML = html;
            } else {
                requestsList.innerHTML = '<p>Заявки не найдены</p>';
            }
        }
    } catch (error) {
        console.error('Ошибка загрузки заявок:', error);
    }
}

// Обновить статус заявки
async function updateRequestStatus(requestId, status) {
    try {
        const response = await fetch(`${API_URL}/admin/requests/${requestId}/status`, {
            method: 'PUT',
            headers: {
                'Content-Type': 'application/json',
                'Authorization': `Bearer ${localStorage.getItem('token')}`
            },
            body: JSON.stringify({ status })
        });
        
        if (response.ok) {
            showMessage('Статус заявки обновлен', 'success');
            loadAllRequests(); // Обновляем список
        } else {
            const data = await response.json();
            showMessage(data.error || 'Ошибка обновления статуса', 'error');
        }
    } catch (error) {
        console.error('Ошибка обновления статуса:', error);
        showMessage('Ошибка соединения с сервером', 'error');
    }
}

// Загрузка всех услуг (админ)
async function loadAllServices() {
    try {
        const response = await fetch(`${API_URL}/admin/services`, {
            headers: {
                'Authorization': `Bearer ${localStorage.getItem('token')}`
            }
        });
        
        if (response.ok) {
            const data = await response.json();
            const servicesList = document.getElementById('servicesList');
            
            if (data.services.length > 0) {
                let html = '<table class="admin-table"><tr><th>ID</th><th>Название</th><th>Описание</th><th>Цена</th><th>Категория</th><th>Действия</th></tr>';
                
                data.services.forEach(service => {
                    html += `
                    <tr>
                        <td>${service.id}</td>
                        <td>${service.name}</td>
                        <td>${service.description || '-'}</td>
                        <td>${service.price || '-'}</td>
                        <td>${service.category || '-'}</td>
                        <td>
                            <button class="btn btn-small" onclick="editService(${service.id})">Редактировать</button>
                            <button class="btn btn-small btn-secondary" onclick="deleteService(${service.id})">Удалить</button>
                        </td>
                    </tr>
                    `;
                });
                
                html += '</table>';
                servicesList.innerHTML = html;
            } else {
                servicesList.innerHTML = '<p>Услуги не найдены</p>';
            }
        }
    } catch (error) {
        console.error('Ошибка загрузки услуг:', error);
    }
}

// Аналогично добавьте функции для loadAllPortfolio и другие