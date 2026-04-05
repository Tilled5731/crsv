<template>
  <div class="chat-users-page">
    <NavBar />
    <ChatBar :uuid="route.params.uuid" :chatType="chatType" :userRole="userRole" />
    
    <div class="users-container">
      <div class="users-header">
        <h1>Участники</h1>
        <p>Список участников чата</p>
      </div>

      <div class="filters">
        <input 
          type="text" 
          v-model="searchQuery" 
          placeholder="Поиск по имени"
          class="search-input"
        />
        
        <label class="checkbox-label">
          <input type="checkbox" v-model="showOnlyOnline" />
          <span>Только онлайн</span>
        </label>
      </div>

      <div v-if="filteredUsers.length === 0" class="empty-state">
        <p>Пользователи не найдены</p>
      </div>

      <div v-else class="users-list">
        <div 
          v-for="user in filteredUsers" 
          :key="user.login"
          class="user-item"
        >
          <div 
            class="user-info"
            @click="goToProfile(user.login)"
          >
            <div class="user-avatar">
              <div v-if="user.image && user.image !== 'null'" class="avatar-image">
                <img :src="`${API_URL}/media/${user.image}`" alt="Аватар">
              </div>
              <div v-else class="avatar-image">
                <img src="/images/avatar-default.svg" alt="Аватар по умолчанию">
              </div>
              <div 
                :class="['status-dot', isOnline(user.login) ? 'status-online' : 'status-offline']"
              ></div>
            </div>
            
            <div class="user-details">
              <div class="user-name">{{ user.full_name }}</div>
              <div class="user-login">{{ user.login }}</div>
            </div>
          </div>

          <button 
            v-if="isAdmin && user.login !== currentLogin"
            @click="removeUser(user.login)"
            class="remove-btn"
          >
            Исключить
          </button>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted, computed } from 'vue'
import { useRouter, useRoute } from 'vue-router'
import api from '../api'
import { useWebSocket } from '../composables/useWS'
import NavBar from '../components/NavBar.vue'
import { API_URL } from '../conf'
import ChatBar from '../components/ChatBar.vue'

const router = useRouter()
const route = useRoute()

const users = ref([])
const searchQuery = ref('')
const showOnlyOnline = ref(false)

const isAdmin = ref(false)
const chatType = ref('')
const userRole = ref('')
const currentLogin = localStorage.getItem('login')

const { wsStore, ensureConnection } = useWebSocket()

const isOnline = (login) => {
  return wsStore.onlineUsers.includes(login)
}

const filteredUsers = computed(() => {
  let result = users.value

  if (searchQuery.value) {
    const query = searchQuery.value.toLowerCase()
    result = result.filter(u =>
      u.full_name.toLowerCase().includes(query)
    )
  }

  if (showOnlyOnline.value) {
    result = result.filter(u => isOnline(u.login))
  }

  return result
})

const loadChatInfo = async () => {
  try {
    const { data } = await api(`/chats/${route.params.uuid}/`, { method: 'GET' })
    if (data.status === 'ok') {
      chatType.value = data.chat.type
      userRole.value = data.chat.role
    }
  } catch (e) {
    alert(e)
  }
}

const loadUsers = async () => {
  try {
    const { data } = await api(`/chats/${route.params.uuid}/users/`, {
      method: 'GET'
    })

    if (data.status === 'ok') {
      users.value = data.users
      isAdmin.value = data.is_admin
    }

  } catch (e) {
    alert(e)
    router.push('/chats')
  }
}

const removeUser = async (login) => {
  if (!confirm(`Исключить пользователя ${login}?`)) return

  try {
    const { data } = await api(`/chats/${route.params.uuid}/users/remove/`, {
      method: 'POST',
      body: JSON.stringify({ login })
    })

    if (data.status === 'ok') {
      users.value = users.value.filter(u => u.login !== login)
    } else {
      alert(data.error || 'Ошибка')
    }

  } catch (e) {
    alert('Ошибка запроса')
  }
}

const goToProfile = (login) => {
  router.push(`/profile/${login}`)
}

onMounted(async () => {
  await loadChatInfo()
  await loadUsers()
  ensureConnection()
})
</script>

<style scoped>
* {
  margin: 0;
  padding: 0;
  box-sizing: border-box;
}

.chat-users-page {
  min-height: 100vh;
  background: #f5f7fa;
}

.users-container {
  max-width: 800px;
  margin: 0 auto;
  padding: 24px;
}

.users-header {
  margin-bottom: 24px;
}

.users-header h1 {
  font-size: 28px;
  font-weight: 600;
  color: #1a1a1a;
  margin-bottom: 8px;
}

.users-header p {
  font-size: 14px;
  color: #6c757d;
}

.filters {
  background: white;
  border-radius: 12px;
  padding: 16px;
  margin-bottom: 20px;
  border: 1px solid #e5e7eb;
  display: flex;
  justify-content: space-between;
  align-items: center;
  flex-wrap: wrap;
  gap: 16px;
}

.search-input {
  flex: 1;
  min-width: 200px;
  padding: 10px 14px;
  border: 1px solid #d1d5db;
  border-radius: 8px;
  font-size: 14px;
  transition: all 0.2s;
  background: white;
  color: #1a1a1a;
}

.search-input:focus {
  outline: none;
  border-color: #3b82f6;
  box-shadow: 0 0 0 3px rgba(59, 130, 246, 0.1);
}

.search-input::placeholder {
  color: #9ca3af;
}

.checkbox-label {
  display: flex;
  align-items: center;
  gap: 8px;
  cursor: pointer;
  font-size: 14px;
  color: #1a1a1a;
}

.checkbox-label input {
  width: 16px;
  height: 16px;
  cursor: pointer;
}

.empty-state {
  text-align: center;
  padding: 60px 20px;
  background: white;
  border-radius: 12px;
  border: 1px solid #e5e7eb;
  color: #6c757d;
  font-size: 14px;
}

.users-list {
  display: flex;
  flex-direction: column;
  gap: 8px;
}

.user-item {
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 16px;
  background: white;
  border-radius: 12px;
  border: 1px solid #e5e7eb;
  transition: all 0.2s;
}

.user-item:hover {
  border-color: #3b82f6;
}

.user-info {
  display: flex;
  align-items: center;
  gap: 16px;
  flex: 1;
  cursor: pointer;
}

.user-avatar {
  position: relative;
  flex-shrink: 0;
}

.avatar-image {
  width: 48px;
  height: 48px;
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
  bottom: 2px;
  right: 2px;
  width: 12px;
  height: 12px;
  border-radius: 50%;
  border: 2px solid white;
}

.status-online {
  background: #22c55e;
}

.status-offline {
  background: #9ca3af;
}

.user-details {
  flex: 1;
}

.user-name {
  font-weight: 600;
  color: #1a1a1a;
  margin-bottom: 4px;
  font-size: 15px;
}

.user-login {
  font-size: 13px;
  color: #6c757d;
}

.remove-btn {
  background: #dc2626;
  color: white;
  border: none;
  border-radius: 6px;
  padding: 6px 14px;
  font-size: 12px;
  font-weight: 500;
  cursor: pointer;
  transition: background 0.2s;
  margin-left: 12px;
  flex-shrink: 0;
}

.remove-btn:hover {
  background: #b91c1c;
}

@media (max-width: 768px) {
  .users-container {
    padding: 16px;
  }

  .users-header h1 {
    font-size: 24px;
  }

  .filters {
    flex-direction: column;
    align-items: stretch;
  }

  .search-input {
    width: 100%;
  }

  .avatar-image {
    width: 40px;
    height: 40px;
  }

  .status-dot {
    width: 10px;
    height: 10px;
  }

  .user-name {
    font-size: 14px;
  }

  .user-login {
    font-size: 12px;
  }

  .remove-btn {
    padding: 4px 10px;
    font-size: 11px;
  }
}

@media (max-width: 480px) {
  .user-item {
    flex-direction: column;
    align-items: stretch;
    gap: 12px;
  }

  .remove-btn {
    margin-left: 0;
    width: 100%;
    padding: 8px;
  }
}
</style>