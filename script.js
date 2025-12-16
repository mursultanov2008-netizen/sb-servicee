// Используем относительный путь к API
const API_URL = window.location.origin + '/api';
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
                    localStorage.removeItem('token');
                }
            } else {
                localStorage.removeItem('token');
            }
        } catch (error) {
            console.error('Ошибка проверки авторизации:', error);
        }
    }
}

// Остальной код остается без изменений...