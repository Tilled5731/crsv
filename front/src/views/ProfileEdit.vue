<template>
  <div class="edit-profile-page">
    <NavBar />
    
    <div class="edit-container">
      <div class="edit-card">
        <div class="edit-header">
          <h1>Редактирование</h1>
          <p>Измените данные профиля</p>
        </div>

        <div v-if="!user" class="loading-state">
          <p>Загрузка...</p>
        </div>

        <form v-else @submit.prevent="handleSubmit" class="edit-form">
          <div class="avatar-section">
            <label class="avatar-label">Фото профиля</label>
            
            <div class="avatar-preview">
              <div v-if="imagePreview" class="avatar-image">
                <img :src="imagePreview" alt="Предпросмотр">
              </div>
              <div v-else-if="user.image && user.image !== 'null' && user.image !== ''" class="avatar-image">
                <img :src="`${API_URL}/media/${user.image}`" alt="Текущее фото">
              </div>
              <div v-else class="avatar-image">
                <img src="/images/avatar-default.svg" alt="Аватар по умолчанию">
              </div>
            </div>
            
            <div class="avatar-actions">
              <label class="upload-btn">
                <input type="file" @change="handleImageChange" accept="image/*" class="file-input">
                Выбрать фото
              </label>
              <button type="button" @click="removeImage" class="remove-btn" v-if="user.image || imagePreview">
                Удалить
              </button>
            </div>
          </div>

          <div class="form-group">
            <label class="form-label">Полное имя</label>
            <input 
              type="text" 
              v-model="form.full_name" 
              class="form-input"
              placeholder="Введите полное имя"
            />
          </div>

          <div class="form-group">
            <label class="form-label">Описание</label>
            <textarea 
              v-model="form.description" 
              rows="4" 
              class="form-textarea"
              placeholder="Расскажите о себе"
            ></textarea>
          </div>

          <div v-if="errorMessage" class="error-message">
            {{ errorMessage }}
          </div>

          <button type="submit" :disabled="loading" class="submit-btn">
            {{ loading ? 'Сохранение...' : 'Сохранить' }}
          </button>
        </form>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import api from '../api'
import { API_URL } from '../conf'
import NavBar from '../components/NavBar.vue'
import { useWebSocket } from '../composables/useWS'

const router = useRouter()
const user = ref(null)
const form = ref({
  full_name: '',
  description: ''
})
const imageFile = ref(null)
const imagePreview = ref('')
const loading = ref(false)
const errorMessage = ref('')
const { ensureConnection } = useWebSocket()

const currentLogin = localStorage.getItem('login')

const loadProfile = async () => {
  try {
    const { data } = await api(`/users/profile/${currentLogin}/`, { method: 'GET' })
    
    if (data.status === 'ok') {
      user.value = data.user
      form.value.full_name = data.user.full_name
      form.value.description = data.user.description || ''
    }
  } catch (error) {
    alert('Ошибка:', error)
    router.push('/chats')
  }
}

const handleImageChange = (event) => {
  const file = event.target.files[0]
  if (file) {
    imageFile.value = file
    imagePreview.value = URL.createObjectURL(file)
  }
}

const removeImage = async () => {
  if (!confirm('Удалить фото профиля?')) return
  
  errorMessage.value = ''
  loading.value = true
  
  try {
    const formData = new FormData()
    formData.append('remove_image', 'true')
    
    const token = localStorage.getItem('token')
    const response = await fetch(`${API_URL}/api/users/profile/${currentLogin}/edit/`, {
      method: 'PUT',
      headers: {
        'Authorization': `Bearer ${token}`
      },
      body: formData
    })
    
    const data = await response.json()
    
    const newToken = response.headers.get('new_token')
    if (newToken) {
      localStorage.setItem('token', newToken)
    }
    
    const userLogin = response.headers.get('login')
    if (userLogin) {
      localStorage.setItem('login', userLogin)
    }
    
    if (data.status === 'ok') {
      user.value.image = null
      imageFile.value = null
      imagePreview.value = ''
      alert('Фото удалено')
    } else {
      errorMessage.value = data.error || 'Ошибка удаления'
    }
  } catch (error) {
    errorMessage.value = 'Ошибка соединения с сервером'
  } finally {
    loading.value = false
  }
}

const handleSubmit = async () => {
  errorMessage.value = ''
  loading.value = true
  
  try {
    const formData = new FormData()
    formData.append('full_name', form.value.full_name)
    formData.append('description', form.value.description)
    
    if (imageFile.value) {
      formData.append('image', imageFile.value)
    }
    
    const token = localStorage.getItem('token')
    const response = await fetch(`${API_URL}/api/users/profile/${currentLogin}/edit/`, {
      method: 'PUT',
      headers: {
        'Authorization': `Bearer ${token}`
      },
      body: formData
    })
    
    const data = await response.json()
    
    const newToken = response.headers.get('new_token')
    if (newToken) {
      localStorage.setItem('token', newToken)
    }
    
    const userLogin = response.headers.get('login')
    if (userLogin) {
      localStorage.setItem('login', userLogin)
    }
    
    if (data.status === 'ok') {
      alert('Профиль обновлён')
      router.push(`/profile/${currentLogin}`)
    } else {
      errorMessage.value = data.error || 'Ошибка сохранения'
    }
  } catch (error) {
    errorMessage.value = 'Ошибка соединения с сервером'
  } finally {
    loading.value = false
  }
}

onMounted(async () => {
  await loadProfile()
  ensureConnection()
})
</script>

<style scoped>
* {
  margin: 0;
  padding: 0;
  box-sizing: border-box;
}

.edit-profile-page {
  min-height: 100vh;
  background: #f5f7fa;
}

.edit-container {
  max-width: 600px;
  margin: 0 auto;
  padding: 40px 24px;
}

.edit-card {
  background: white;
  border-radius: 16px;
  padding: 40px;
  border: 1px solid #e5e7eb;
}

.edit-header {
  text-align: center;
  margin-bottom: 32px;
}

.edit-header h1 {
  font-size: 28px;
  font-weight: 600;
  color: #1a1a1a;
  margin-bottom: 8px;
}

.edit-header p {
  font-size: 14px;
  color: #6c757d;
}

.loading-state {
  text-align: center;
  padding: 40px 20px;
  color: #6c757d;
  font-size: 14px;
}

.edit-form {
  display: flex;
  flex-direction: column;
  gap: 24px;
}

.avatar-section {
  text-align: center;
}

.avatar-label {
  display: block;
  font-size: 14px;
  font-weight: 500;
  color: #1a1a1a;
  margin-bottom: 12px;
}

.avatar-preview {
  display: flex;
  justify-content: center;
  margin-bottom: 16px;
}

.avatar-image {
  width: 120px;
  height: 120px;
  border-radius: 50%;
  overflow: hidden;
}

.avatar-image img {
  width: 100%;
  height: 100%;
  object-fit: cover;
}

.avatar-actions {
  display: flex;
  gap: 12px;
  justify-content: center;
}

.upload-btn {
  background: white;
  color: #3b82f6;
  border: 1px solid #3b82f6;
  border-radius: 8px;
  padding: 8px 16px;
  font-size: 13px;
  font-weight: 500;
  cursor: pointer;
  transition: all 0.2s;
  display: inline-block;
}

.upload-btn:hover {
  background: #eff6ff;
}

.file-input {
  display: none;
}

.remove-btn {
  background: white;
  color: #dc2626;
  border: 1px solid #dc2626;
  border-radius: 8px;
  padding: 8px 16px;
  font-size: 13px;
  font-weight: 500;
  cursor: pointer;
  transition: all 0.2s;
}

.remove-btn:hover {
  background: #fef2f2;
}

.form-group {
  display: flex;
  flex-direction: column;
  gap: 8px;
}

.form-label {
  font-size: 14px;
  font-weight: 500;
  color: #1a1a1a;
}

.form-input {
  width: 100%;
  padding: 10px 14px;
  border: 1px solid #d1d5db;
  border-radius: 8px;
  font-size: 14px;
  transition: all 0.2s;
  background: white;
  color: #1a1a1a;
}

.form-input:focus {
  outline: none;
  border-color: #3b82f6;
  box-shadow: 0 0 0 3px rgba(59, 130, 246, 0.1);
}

.form-input::placeholder {
  color: #9ca3af;
}

.form-textarea {
  width: 100%;
  padding: 10px 14px;
  border: 1px solid #d1d5db;
  border-radius: 8px;
  font-size: 14px;
  transition: all 0.2s;
  background: white;
  color: #1a1a1a;
  resize: vertical;
  font-family: inherit;
}

.form-textarea:focus {
  outline: none;
  border-color: #3b82f6;
  box-shadow: 0 0 0 3px rgba(59, 130, 246, 0.1);
}

.form-textarea::placeholder {
  color: #9ca3af;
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
  font-size: 15px;
  font-weight: 500;
  cursor: pointer;
  transition: background 0.2s;
  margin-top: 8px;
}

.submit-btn:hover {
  background: #2563eb;
}

.submit-btn:disabled {
  background: #9ca3af;
  cursor: not-allowed;
}

@media (max-width: 768px) {
  .edit-container {
    padding: 24px 16px;
  }

  .edit-card {
    padding: 32px 24px;
  }

  .edit-header h1 {
    font-size: 24px;
  }

  .avatar-image {
    width: 100px;
    height: 100px;
  }
}

@media (max-width: 480px) {
  .edit-card {
    padding: 24px 16px;
  }

  .edit-header h1 {
    font-size: 20px;
  }

  .avatar-image {
    width: 80px;
    height: 80px;
  }

  .upload-btn,
  .remove-btn {
    padding: 6px 12px;
    font-size: 12px;
  }
}
</style>