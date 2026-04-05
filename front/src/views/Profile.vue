<template>
  <div class="profile-page">
    <NavBar />
    
    <div v-if="user" class="profile-container">
      <div class="profile-card">
        <div class="profile-avatar">
          <div class="avatar-wrapper">
            <div v-if="user.image && user.image !== 'null' && user.image !== ''" class="avatar-image">
              <img :src="`${API_URL}/media/${user.image}`" alt="Аватар">
            </div>
            <div v-else class="avatar-image">
              <img src="/images/avatar-default.svg" alt="Аватар по умолчанию">
            </div>
            <div 
              :class="['status-dot', isOnline(user.login) ? 'status-online' : 'status-offline']"
            ></div>
          </div>
        </div>
        
        <div class="profile-info">
          <div class="name-status">
            <h2 class="profile-name">{{ user.full_name }}</h2>
          </div>
          <p class="profile-login">{{ user.login }}</p>
          <p class="profile-description">{{ user.description || 'Нет описания' }}</p>
        </div>
        
        <div class="profile-actions">
          <div v-if="isCurrentUser">
            <button @click="editProfile" class="action-btn edit-btn">
              Редактировать
            </button>
          </div>
          
          <div v-else>
            <button @click="sendMessage" :disabled="isLoading" class="action-btn message-btn">
              {{ isLoading ? 'Создание...' : 'Написать' }}
            </button>
          </div>
        </div>
      </div>
    </div>
    
    <div v-else class="loading-state">
      <p>Загрузка...</p>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted, computed, watch } from 'vue'
import { useRouter, useRoute } from 'vue-router'
import api from '../api'
import NavBar from '../components/NavBar.vue'
import { API_URL } from '../conf'
import { useWebSocket } from '../composables/useWS'

const router = useRouter()
const route = useRoute()
const user = ref(null)
const isLoading = ref(false)
const { wsStore, ensureConnection } = useWebSocket()
const currentLogin = localStorage.getItem('login')

const isOnline = (login) => {
  return wsStore.onlineUsers.includes(login)
}

const isCurrentUser = computed(() => {
  return user.value && user.value.login === currentLogin
})

const loadProfile = async () => {
  let login = route.params.login
  
  if (!login) {
    if (currentLogin) {
      router.replace(`/profile/${currentLogin}`)
      return
    } else {
      router.push('/authorisation')
      return
    }
  }
  
  try {
    const { data } = await api(`/users/profile/${login}/`, { method: 'GET' })
    
    if (data.status === 'ok') {
      user.value = data.user
    } else {
      router.push('/chats')
    }
  } catch (error) {
    router.push('/chats')
  }
}

const editProfile = () => {
  router.push(`/profile_edit`)
}

const sendMessage = async () => {
  if (!user.value) return
  
  isLoading.value = true
  
  try {
    const { data } = await api('/chats/new_private_chat/', {
      method: 'POST',
      body: JSON.stringify({
        login: user.value.login
      })
    })
    
    if (data.status === 'ok') {
      router.push(`/chat/${data.chat.uuid}`)
    } else {
      alert(data.error || 'Не удалось создать чат')
    }
  } catch (error) {
    alert('Ошибка соединения с сервером')
  } finally {
    isLoading.value = false
  }
}

watch(() => route.params.login, () => {
  loadProfile()
})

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

.profile-page {
  min-height: 100vh;
  background: #f5f7fa;
}

.profile-container {
  max-width: 600px;
  margin: 0 auto;
  padding: 40px 24px;
}

.profile-card {
  background: white;
  border-radius: 16px;
  padding: 40px;
  text-align: center;
  border: 1px solid #e5e7eb;
}

.profile-avatar {
  display: flex;
  justify-content: center;
  margin-bottom: 24px;
}

.avatar-wrapper {
  position: relative;
  display: inline-block;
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

.status-dot {
  position: absolute;
  bottom: 4px;
  right: 4px;
  width: 16px;
  height: 16px;
  border-radius: 50%;
  border: 2px solid white;
}

.status-online {
  background: #22c55e;
}

.status-offline {
  background: #9ca3af;
}

.profile-info {
  margin-bottom: 32px;
}

.name-status {
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 12px;
  margin-bottom: 8px;
  flex-wrap: wrap;
}

.profile-name {
  font-size: 24px;
  font-weight: 600;
  color: #1a1a1a;
}

.status-text {
  font-size: 12px;
}

.online-text {
  color: #22c55e;
  font-weight: 500;
}

.offline-text {
  color: #9ca3af;
}

.profile-login {
  font-size: 14px;
  color: #6c757d;
  margin-bottom: 16px;
}

.profile-description {
  font-size: 14px;
  color: #4a5568;
  line-height: 1.5;
}

.profile-actions {
  display: flex;
  justify-content: center;
}

.action-btn {
  padding: 10px 24px;
  border: none;
  border-radius: 8px;
  font-size: 14px;
  font-weight: 500;
  cursor: pointer;
  transition: all 0.2s;
}

.edit-btn {
  background: #3b82f6;
  color: white;
}

.edit-btn:hover {
  background: #2563eb;
}

.message-btn {
  background: #3b82f6;
  color: white;
}

.message-btn:hover:not(:disabled) {
  background: #2563eb;
}

.message-btn:disabled {
  background: #9ca3af;
  cursor: not-allowed;
}

.loading-state {
  text-align: center;
  padding: 60px 20px;
  color: #6c757d;
  font-size: 14px;
}

@media (max-width: 768px) {
  .profile-container {
    padding: 24px 16px;
  }

  .profile-card {
    padding: 32px 24px;
  }

  .avatar-image {
    width: 100px;
    height: 100px;
  }

  .profile-name {
    font-size: 20px;
  }
  
  .status-dot {
    width: 14px;
    height: 14px;
  }
}

@media (max-width: 480px) {
  .profile-card {
    padding: 24px 16px;
  }

  .avatar-image {
    width: 80px;
    height: 80px;
  }

  .profile-name {
    font-size: 18px;
  }
  
  .status-dot {
    width: 12px;
    height: 12px;
  }

  .action-btn {
    padding: 8px 20px;
    font-size: 13px;
  }
}
</style>