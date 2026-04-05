<template>
  <div class="edit-chat-page">
    <NavBar />
    <ChatBar :uuid="route.params.uuid" :chatType="chatType" :userRole="userRole" />
    
    <div class="edit-container">
      <div class="edit-card">
        <div class="edit-header">
          <h1>Редактирование</h1>
          <p>Измените данные чата</p>
        </div>

        <div v-if="loading" class="loading-state">
          <p>Загрузка...</p>
        </div>

        <form v-else-if="chat" @submit.prevent="handleSubmit" class="edit-form">
          <div class="form-group">
            <label class="form-label">Название</label>
            <input 
              type="text" 
              v-model="form.name" 
              class="form-input"
              placeholder="Введите название"
              required
            />
          </div>

          <div class="form-group">
            <label class="form-label">Фото</label>
            
            <label class="file-label">
              <input 
                type="file" 
                @change="handleImageChange" 
                accept="image/*" 
                class="file-input"
              />
              <span class="file-button">Выбрать файл</span>
            </label>
            
            <div v-if="imagePreview" class="image-preview">
              <img :src="imagePreview" alt="Предпросмотр">
              <button type="button" @click="removeImage" class="remove-preview-btn">
                Удалить
              </button>
            </div>
            
            <div v-else-if="chat.image && chat.image !== '' && chat.image !== 'null'" class="image-preview">
              <img :src="`${API_URL}/media/${chat.image}`" alt="Текущее фото">
              <button type="button" @click="removeImage" class="remove-preview-btn">
                Удалить
              </button>
            </div>
            
            <div v-else class="no-image">
              <span>Нет фото</span>
            </div>
          </div>

          <div v-if="errorMessage" class="error-message">
            {{ errorMessage }}
          </div>

          <button type="submit" :disabled="saving" class="submit-btn">
            {{ saving ? 'Сохранение...' : 'Сохранить' }}
          </button>
        </form>
        
        <div v-else-if="!loading && !chat" class="error-state">
          <p>Чат не найден</p>
          <router-link to="/chats" class="back-link">
            Вернуться к чатам
          </router-link>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { useRouter, useRoute } from 'vue-router'
import { API_URL } from '../conf'
import NavBar from '../components/NavBar.vue'
import { useWebSocket } from '../composables/useWS'
import ChatBar from '../components/ChatBar.vue'
import api from '../api'

const router = useRouter()
const route = useRoute()
const chat = ref(null)
const chatType = ref('')
const userRole = ref('')
const loading = ref(true)
const saving = ref(false)
const errorMessage = ref('')
const imageFile = ref(null)
const imagePreview = ref('')
const removeImageFlag = ref(false)
const { ensureConnection } = useWebSocket()

const form = ref({
  name: '',
})

const loadChat = async () => {
  const uuid = route.params.uuid
  
  try {
    const { data } = await api(`/chats/${uuid}/`, {
      method: 'GET'
    })
    
    if (data.status === 'ok') {
      chat.value = data.chat
      chatType.value = data.chat.type
      userRole.value = data.chat.role
      form.value.name = data.chat.name
    } else {
      errorMessage.value = data.error || 'Ошибка загрузки'
      setTimeout(() => {
        router.push('/chats')
      }, 1500)
    }
  } catch (error) {
    errorMessage.value = 'Ошибка соединения'
    setTimeout(() => {
      router.push('/chats')
    }, 1500)
  } finally {
    loading.value = false
  }
}

const handleImageChange = (event) => {
  const file = event.target.files[0]
  if (file) {
    imageFile.value = file
    imagePreview.value = URL.createObjectURL(file)
    removeImageFlag.value = false
  }
}

const removeImage = () => {
  imageFile.value = null
  imagePreview.value = ''
  removeImageFlag.value = true
}

const handleSubmit = async () => {
  errorMessage.value = ''
  saving.value = true
  
  try {
    const formData = new FormData()
    formData.append('name', form.value.name)
    
    if (imageFile.value) {
      formData.append('image', imageFile.value)
    }
    
    if (removeImageFlag.value && !imageFile.value) {
      formData.append('remove_image', 'true')
    }
    
    const token = localStorage.getItem('token')
    const response = await fetch(`${API_URL}/api/chats/${route.params.uuid}/edit/`, {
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
      router.push(`/chat/${route.params.uuid}`)
    } else {
      errorMessage.value = data.error || 'Ошибка сохранения'
    }
  } catch (error) {
    errorMessage.value = 'Ошибка соединения'
  } finally {
    saving.value = false
  }
}

onMounted(async () => {
  await loadChat()
  ensureConnection()
})
</script>

<style scoped>
* {
  margin: 0;
  padding: 0;
  box-sizing: border-box;
}

.edit-chat-page {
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

.loading-state,
.error-state {
  text-align: center;
  padding: 40px 20px;
}

.loading-state p,
.error-state p {
  color: #6c757d;
  font-size: 14px;
  margin-bottom: 16px;
}

.edit-form {
  display: flex;
  flex-direction: column;
  gap: 24px;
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

.file-label {
  display: inline-block;
}

.file-input {
  display: none;
}

.file-button {
  display: inline-block;
  background: white;
  color: #3b82f6;
  border: 1px solid #3b82f6;
  border-radius: 8px;
  padding: 8px 16px;
  font-size: 13px;
  font-weight: 500;
  cursor: pointer;
  transition: all 0.2s;
}

.file-button:hover {
  background: #eff6ff;
}

.image-preview {
  margin-top: 12px;
  display: flex;
  align-items: center;
  gap: 12px;
  flex-wrap: wrap;
}

.image-preview img {
  width: 100px;
  height: 100px;
  border-radius: 8px;
  object-fit: cover;
  border: 1px solid #e5e7eb;
}

.remove-preview-btn {
  background: white;
  color: #dc2626;
  border: 1px solid #dc2626;
  border-radius: 6px;
  padding: 6px 12px;
  font-size: 12px;
  cursor: pointer;
  transition: all 0.2s;
}

.remove-preview-btn:hover {
  background: #fef2f2;
}

.no-image {
  margin-top: 12px;
  padding: 12px;
  background: #f8fafc;
  border-radius: 8px;
  color: #6c757d;
  font-size: 13px;
  text-align: center;
  border: 1px solid #e5e7eb;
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

.back-link {
  display: inline-block;
  background: #3b82f6;
  color: white;
  text-decoration: none;
  padding: 10px 20px;
  border-radius: 8px;
  font-size: 13px;
  font-weight: 500;
  transition: background 0.2s;
}

.back-link:hover {
  background: #2563eb;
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

  .form-input {
    padding: 8px 12px;
    font-size: 13px;
  }
}

@media (max-width: 480px) {
  .edit-card {
    padding: 24px 16px;
  }

  .edit-header h1 {
    font-size: 20px;
  }

  .image-preview img {
    width: 80px;
    height: 80px;
  }
}
</style>