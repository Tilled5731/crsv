<template>
  <div class="users-page">
    <NavBar />
    
    <div class="users-container">
      <div class="users-header">
        <h1>Пользователи</h1>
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
          <span>Показывать только онлайн</span>
        </label>
      </div>

      <div v-if="filteredUsers.length === 0" class="empty-state">
        <p>Пользователи не найдены</p>
      </div>

      <div v-else class="users-list">
        <div 
          v-for="user in filteredUsers" 
          :key="user.login" 
          @click="goToProfile(user.login)"
          class="user-item"
        >
          <div class="user-avatar">
            <div class="avatar-wrapper">
              <div v-if="user.image && user.image !== '' && user.image !== 'null'" class="avatar-image">
                <img :src="`${API_URL}/media/${user.image}`" alt="Аватар">
              </div>
              <div v-else class="avatar-image">
                <img src="/images/avatar-default.svg" alt="Аватар по умолчанию">
              </div>
            </div>
          </div>
          
          <div class="user-info">
            <div class="user-name">{{ user.full_name }}</div>
            <div class="user-login">{{ user.login }}</div>
          </div>
          
          <div class="user-status">
            <span :class="isOnline(user.login) ? 'status-online' : 'status-offline'">
              {{ isOnline(user.login) ? 'онлайн' : 'офлайн' }}
            </span>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted, computed } from 'vue'
import { useRouter } from 'vue-router'
import api from '../api'
import { useWebSocket } from '../composables/useWS'
import NavBar from '../components/NavBar.vue'
import { API_URL } from '../conf'

const router = useRouter()
const users = ref([])
const searchQuery = ref('')
const showOnlyOnline = ref(false)
const { wsStore, ensureConnection } = useWebSocket()

const isOnline = (login) => {
  return wsStore.onlineUsers.includes(login)
}

const filteredUsers = computed(() => {
  let result = users.value
  
  if (searchQuery.value) {
    const query = searchQuery.value.toLowerCase()
    result = result.filter(user => 
      user.full_name.toLowerCase().includes(query)
    )
  }
  
  if (showOnlyOnline.value) {
    result = result.filter(user => isOnline(user.login))
  }
  
  return result
})

const loadUsers = async () => {
  try {
    const { data } = await api('/users/users/', { method: 'GET' })
    
    if (data.status === 'ok') {
      const currentLogin = localStorage.getItem('login')
      users.value = data.users.filter(user => user.login !== currentLogin)
    }
    
  } catch (error) {
    router.push('/authorisation')
  }
}

const goToProfile = (login) => {
  router.push(`/profile/${login}`)
}

onMounted(async () => {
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

.users-page {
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
  gap: 16px;
  padding: 16px;
  background: white;
  border-radius: 12px;
  cursor: pointer;
  transition: all 0.2s;
  border: 1px solid #e5e7eb;
}

.user-item:hover {
  background: #f8fafc;
  border-color: #3b82f6;
  transform: translateX(4px);
}

.user-avatar {
  flex-shrink: 0;
}

.avatar-wrapper {
  position: relative;
  display: inline-block;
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
  bottom: 0;
  right: 0;
  width: 12px;
  height: 12px;
  border-radius: 50%;
  border: 2px solid white;
}

.user-info {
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

.user-status {
  flex-shrink: 0;
  font-size: 12px;
  font-weight: 500;
}

.user-status .status-online {
  color: #22c55e;
}

.user-status .status-offline {
  color: #9ca3af;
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
    width: 44px;
    height: 44px;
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
}

@media (max-width: 480px) {
  .user-item {
    padding: 12px;
  }

  .avatar-image {
    width: 40px;
    height: 40px;
  }

  .status-dot {
    width: 9px;
    height: 9px;
  }

  .user-name {
    font-size: 13px;
  }
}
</style>