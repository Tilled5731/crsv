<template>
  <div class="create-chat-page">
    <NavBar />
    
    <div class="create-container">
      <div class="create-card">
        <div class="create-header">
          <h1>Создание чата</h1>
          <p>Заполните данные для создания нового чата</p>
        </div>

        <form @submit.prevent="handleSubmit" class="create-form">
          <div class="form-group">
            <label class="form-label">Тип чата</label>
            <select v-model="form.type" class="form-select">
              <option value="g">Группа</option>
              <option value="c">Канал</option>
            </select>
          </div>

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
            </div>
          </div>

          <div v-if="errorMessage" class="error-message">
            {{ errorMessage }}
          </div>

          <button type="submit" :disabled="loading" class="submit-btn">
            {{ loading ? 'Создание...' : 'Создать' }}
          </button>
        </form>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { API_URL } from '../conf'
import NavBar from '../components/NavBar.vue'
import { useWebSocket } from '../composables/useWS'

const { ensureConnection } = useWebSocket()
const router = useRouter()
const loading = ref(false)
const errorMessage = ref('')
const imageFile = ref(null)
const imagePreview = ref('')

const form = ref({
  type: 'g',
  name: '',
})

const handleImageChange = (event) => {
  const file = event.target.files[0]
  if (file) {
    imageFile.value = file
    imagePreview.value = URL.createObjectURL(file)
  }
}

const handleSubmit = async () => {
  errorMessage.value = ''
  loading.value = true
  
  try {
    const formData = new FormData()
    formData.append('type', form.value.type)
    formData.append('name', form.value.name)
    
    if (imageFile.value) {
      formData.append('image', imageFile.value)
    }
    
    const response = await fetch(`${API_URL}/api/chats/create_chat/`, {
      method: 'POST',
      headers: {
        'Authorization': `Bearer ${localStorage.getItem('token')}`
      },
      body: formData
    })
    
    const data = await response.json()
    
    if (data.status === 'ok') {
      router.push(`/chat/${data.chat.uuid}`)
    } else {
      errorMessage.value = data.error || 'Ошибка создания'
    }
  } catch (error) {
    errorMessage.value = 'Ошибка соединения'
  } finally {
    loading.value = false
  }
}

onMounted(() => {
  ensureConnection()
})
</script>

<style scoped>
* {
  margin: 0;
  padding: 0;
  box-sizing: border-box;
}

.create-chat-page {
  min-height: 100vh;
  background: #f5f7fa;
}

.create-container {
  max-width: 600px;
  margin: 0 auto;
  padding: 40px 24px;
}

.create-card {
  background: white;
  border-radius: 16px;
  padding: 40px;
  border: 1px solid #e5e7eb;
}

.create-header {
  text-align: center;
  margin-bottom: 32px;
}

.create-header h1 {
  font-size: 28px;
  font-weight: 600;
  color: #1a1a1a;
  margin-bottom: 8px;
}

.create-header p {
  font-size: 14px;
  color: #6c757d;
}

.create-form {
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

.form-input,
.form-select {
  width: 100%;
  padding: 10px 14px;
  border: 1px solid #d1d5db;
  border-radius: 8px;
  font-size: 14px;
  transition: all 0.2s;
  background: white;
  color: #1a1a1a;
}

.form-input:focus,
.form-select:focus {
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
}

.image-preview img {
  width: 100px;
  height: 100px;
  border-radius: 8px;
  object-fit: cover;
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

@media (max-width: 768px) {
  .create-container {
    padding: 24px 16px;
  }

  .create-card {
    padding: 32px 24px;
  }

  .create-header h1 {
    font-size: 24px;
  }

  .form-input,
  .form-select {
    padding: 8px 12px;
    font-size: 13px;
  }
}

@media (max-width: 480px) {
  .create-card {
    padding: 24px 16px;
  }

  .create-header h1 {
    font-size: 20px;
  }
}
</style>