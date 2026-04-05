<template>
  <div class="auth-page">
    <div class="auth-card">
      <div class="auth-header">
        <h1>Чат</h1>
        <p>Войдите в аккаунт</p>
      </div>

      <form @submit.prevent="handleLogin" class="auth-form">
        <input
          type="text"
          v-model="form.login"
          placeholder="Логин"
          class="auth-input"
        />

        <div class="password-wrapper">
          <input
            :type="showPassword ? 'text' : 'password'"
            v-model="form.password"
            placeholder="Пароль"
            class="auth-input"
          />
          <button 
            type="button" 
            @click="showPassword = !showPassword"
            class="password-toggle"
          >
            {{ showPassword ? 'Скрыть' : 'Показать' }}
          </button>
        </div>

        <div v-if="errorMessage" class="error-message">
          {{ errorMessage }}
        </div>

        <button type="submit" class="submit-btn">
          Войти
        </button>
      </form>

      <div class="auth-footer">
        <p>Нет аккаунта?</p>
        <router-link to="/registration" class="register-link">
          Зарегистрироваться
        </router-link>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { API_URL } from '../conf'

const router = useRouter()
const showPassword = ref(false)

const form = ref({
  login: '',
  password: ''
})
const errorMessage = ref('')

const handleLogin = async () => {
  errorMessage.value = ''
  
  if (!form.value.login || !form.value.password) {
    errorMessage.value = 'Пожалуйста, заполните все поля'
    return
  }

  try {
    const response = await fetch(`${API_URL}/api/users/login/`, {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
      },
      body: JSON.stringify({
        login: form.value.login,
        password: form.value.password
      })
    })
    
    const data = await response.json()
    
    if (data.status === 'ok') {
      localStorage.setItem('token', data.token)
      router.push('/chats')
    } else {
      if (data.errors) {
        const errors = Object.values(data.errors).flat()
        errorMessage.value = errors.join(', ')
      } else if (data.error) {
        errorMessage.value = data.error
      } else {
        errorMessage.value = 'Ошибка авторизации'
      }
    }
  } catch (error) {
    errorMessage.value = 'Ошибка соединения с сервером'
  }
}

onMounted(() => {
  const token = localStorage.getItem('token')
  if (token) {
    router.push('/chats')
  }
})
</script>

<style scoped>
* {
  margin: 0;
  padding: 0;
  box-sizing: border-box;
}

.auth-page {
  min-height: 100vh;
  background: #f0f4f8;
  display: flex;
  align-items: center;
  justify-content: center;
  padding: 20px;
}

.auth-card {
  background: white;
  border-radius: 16px;
  padding: 48px 40px;
  width: 100%;
  max-width: 400px;
  box-shadow: 0 4px 12px rgba(0, 0, 0, 0.1);
}

.auth-header {
  text-align: center;
  margin-bottom: 40px;
}

.auth-header h1 {
  font-size: 32px;
  font-weight: 600;
  color: #1a1a1a;
  margin-bottom: 8px;
}

.auth-header p {
  font-size: 14px;
  color: #6c757d;
}

.auth-form {
  display: flex;
  flex-direction: column;
  gap: 20px;
}

.auth-input {
  width: 100%;
  padding: 12px 16px;
  border: 1px solid #d1d5db;
  border-radius: 8px;
  font-size: 15px;
  transition: all 0.2s;
  background: white;
  color: #1a1a1a;
}

.auth-input:focus {
  outline: none;
  border-color: #3b82f6;
  box-shadow: 0 0 0 3px rgba(59, 130, 246, 0.1);
}

.auth-input::placeholder {
  color: #9ca3af;
}

.password-wrapper {
  position: relative;
}

.password-toggle {
  position: absolute;
  right: 12px;
  top: 50%;
  transform: translateY(-50%);
  background: none;
  border: none;
  cursor: pointer;
  font-size: 13px;
  color: #6c757d;
  padding: 4px 8px;
  border-radius: 4px;
}

.password-toggle:hover {
  color: #3b82f6;
  background: #f0f4f8;
}

.error-message {
  padding: 10px 12px;
  background: #fee;
  border-radius: 8px;
  color: #dc2626;
  font-size: 13px;
  border-left: 3px solid #dc2626;
}

.submit-btn {
  background: #3b82f6;
  color: white;
  border: none;
  border-radius: 8px;
  padding: 12px;
  font-size: 16px;
  font-weight: 500;
  cursor: pointer;
  transition: background 0.2s;
  margin-top: 4px;
}

.submit-btn:hover {
  background: #2563eb;
}

.submit-btn:active {
  background: #1d4ed8;
}

.auth-footer {
  margin-top: 32px;
  text-align: center;
  padding-top: 24px;
  border-top: 1px solid #e5e7eb;
}

.auth-footer p {
  color: #6c757d;
  font-size: 14px;
  margin-bottom: 8px;
}

.register-link {
  color: #3b82f6;
  text-decoration: none;
  font-weight: 500;
  font-size: 14px;
  transition: color 0.2s;
}

.register-link:hover {
  color: #2563eb;
  text-decoration: underline;
}

@media (max-width: 768px) {
  .auth-card {
    padding: 32px 24px;
  }

  .auth-header h1 {
    font-size: 28px;
  }

  .auth-input {
    padding: 10px 14px;
    font-size: 14px;
  }

  .submit-btn {
    padding: 10px;
    font-size: 15px;
  }
}

@media (max-width: 480px) {
  .auth-card {
    padding: 28px 20px;
  }

  .auth-header {
    margin-bottom: 32px;
  }

  .auth-header h1 {
    font-size: 24px;
  }
}
</style>