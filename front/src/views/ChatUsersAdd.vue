<template>
  <div class="add-users-page">
    <NavBar />
    <ChatBar :uuid="route.params.uuid" :chatType="chatType" :userRole="userRole" />
    
    <div class="add-container">
      <div class="add-card">
        <div class="add-header">
          <h1>Добавление участников</h1>
          <p>Выберите пользователей для добавления в чат</p>
        </div>

        <div class="search-section">
          <input 
            type="text" 
            v-model="searchQuery" 
            placeholder="Поиск по имени или логину"
            class="search-input"
          />
        </div>

        <div v-if="filteredUsers.length === 0 && users.length > 0" class="empty-state">
          <p>Пользователи не найдены</p>
        </div>

        <div v-else-if="users.length === 0" class="empty-state">
          <p>Нет доступных пользователей</p>
        </div>

        <div v-else class="users-list">
          <label 
            v-for="user in filteredUsers" 
            :key="user.login"
            class="user-item"
          >
            <input 
              type="checkbox" 
              :value="user.login" 
              v-model="selected"
              class="user-checkbox"
            />

            <div class="user-avatar">
              <div v-if="user.image && user.image !== 'null' && user.image !== ''" class="avatar-image">
                <img :src="`${API_URL}/media/${user.image}`" alt="Аватар">
              </div>
              <div v-else class="avatar-image">
                <img src="/images/avatar-default.svg" alt="Аватар по умолчанию">
              </div>
            </div>

            <div class="user-info">
              <div class="user-name">{{ user.full_name }}</div>
              <div class="user-login">{{ user.login }}</div>
            </div>
          </label>
        </div>

        <button 
          @click="addUsers" 
          :disabled="selected.length === 0"
          class="add-btn"
        >
          Добавить ({{ selected.length }})
        </button>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted, computed } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import api from '../api'
import NavBar from '../components/NavBar.vue'
import { useWebSocket } from '../composables/useWS'
import { API_URL } from '../conf'
import ChatBar from '../components/ChatBar.vue'

const route = useRoute()
const router = useRouter()
const { ensureConnection } = useWebSocket()

const users = ref([])
const selected = ref([])
const searchQuery = ref('')
const chatType = ref('')
const userRole = ref('')

const canAddUsers = computed(() => {
  return userRole.value === 'a'
})

const filteredUsers = computed(() => {
  if (!searchQuery.value) {
    return users.value
  }
  
  const query = searchQuery.value.toLowerCase()
  return users.value.filter(user => 
    user.full_name.toLowerCase().includes(query) ||
    user.login.toLowerCase().includes(query)
  )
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
    const { data } = await api(`/chats/${route.params.uuid}/add_users/`, {
      method: 'GET'
    })

    if (data.status === 'ok') {
      users.value = data.users
    } else {
      alert(data.error)
      router.push('/chats')
    }

  } catch (e) {
    alert(e)
    router.push('/chats')
  }
}

const addUsers = async () => {
  if (selected.value.length === 0) {
    alert('Выберите пользователей')
    return
  }

  try {
    const { data } = await api(`/chats/${route.params.uuid}/add_users/add/`, {
      method: 'POST',
      body: JSON.stringify({ logins: selected.value })
    })

    if (data.status === 'ok') {
      alert('Пользователи добавлены')
      router.push(`/chat/${route.params.uuid}`)
    } else {
      alert(data.error)
    }

  } catch (e) {
    alert('Ошибка запроса')
  }
}

onMounted(async () => {
  await loadChatInfo()
  
  if (userRole.value !== 'a') {
    alert('У вас нет прав для добавления участников')
    router.push(`/chat/${route.params.uuid}`)
    return
  }
  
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

.add-users-page {
  min-height: 100vh;
  background: #f5f7fa;
}

.add-container {
  max-width: 600px;
  margin: 0 auto;
  padding: 40px 24px;
}

.add-card {
  background: white;
  border-radius: 16px;
  padding: 40px;
  border: 1px solid #e5e7eb;
}

.add-header {
  text-align: center;
  margin-bottom: 32px;
}

.add-header h1 {
  font-size: 28px;
  font-weight: 600;
  color: #1a1a1a;
  margin-bottom: 8px;
}

.add-header p {
  font-size: 14px;
  color: #6c757d;
}

.search-section {
  margin-bottom: 24px;
}

.search-input {
  width: 100%;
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

.empty-state {
  text-align: center;
  padding: 60px 20px;
  color: #6c757d;
  font-size: 14px;
}

.users-list {
  display: flex;
  flex-direction: column;
  gap: 12px;
  max-height: 400px;
  overflow-y: auto;
  margin-bottom: 24px;
}

.user-item {
  display: flex;
  align-items: center;
  gap: 16px;
  padding: 12px;
  background: #f8fafc;
  border-radius: 12px;
  cursor: pointer;
  transition: all 0.2s;
  border: 1px solid #e5e7eb;
}

.user-item:hover {
  background: #eff6ff;
  border-color: #3b82f6;
}

.user-checkbox {
  width: 18px;
  height: 18px;
  cursor: pointer;
  flex-shrink: 0;
}

.user-avatar {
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

.add-btn {
  width: 100%;
  background: #3b82f6;
  color: white;
  border: none;
  border-radius: 8px;
  padding: 12px;
  font-size: 15px;
  font-weight: 500;
  cursor: pointer;
  transition: background 0.2s;
}

.add-btn:hover:not(:disabled) {
  background: #2563eb;
}

.add-btn:disabled {
  background: #9ca3af;
  cursor: not-allowed;
  opacity: 0.6;
}

@media (max-width: 768px) {
  .add-container {
    padding: 24px 16px;
  }

  .add-card {
    padding: 32px 24px;
  }

  .add-header h1 {
    font-size: 24px;
  }

  .avatar-image {
    width: 40px;
    height: 40px;
  }

  .user-name {
    font-size: 14px;
  }

  .user-login {
    font-size: 12px;
  }
}

@media (max-width: 480px) {
  .add-card {
    padding: 24px 16px;
  }

  .add-header h1 {
    font-size: 20px;
  }

  .user-item {
    padding: 10px;
  }
}
</style>