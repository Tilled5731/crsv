<template>
  <div class="chats-page">
    <NavBar />
    
    <div class="chats-container">
      <div class="chats-header">
        <h1>Чаты</h1>
        <button @click="goToCreateChat" class="create-btn">Создать чат</button>
      </div>

      <div v-if="chats.length === 0" class="empty-state">
        <p>Нет чатов</p>
      </div>

      <div v-else class="chats-list">
        <div 
          v-for="chat in chats" 
          :key="chat.uuid"
          @click="openChat(chat.uuid)"
          class="chat-item"
        >
          <div class="chat-avatar">
            <div v-if="chat.image && chat.image !== '' && chat.image !== 'null'" class="avatar-image">
              <img :src="`${API_URL}/media/${chat.image}`" alt="Аватар">
            </div>
            <div v-else-if="chat.type === 'p'" class="avatar-image">
              <img src="/images/avatar-default.svg" alt="Аватар по умолчанию">
            </div>
            <div v-else class="avatar-image">
              <img src="/images/group-default.png" alt="Группа по умолчанию">
            </div>
            <div 
              v-if="chat.type === 'p' && chat.other_user && isOnline(chat.other_user.login)"
              class="online-indicator"
            ></div>
          </div>
          
          <div class="chat-info">
            <div class="chat-name">
              {{ chat.name }}
              <span v-if="chat.type === 'p' && chat.other_user && isOnline(chat.other_user.login)" class="online-status">
                онлайн
              </span>
              <span v-else-if="chat.type === 'p' && chat.other_user && !isOnline(chat.other_user.login)" class="offline-status">
                офлайн
              </span>
            </div>
            
            <div class="chat-preview">
              <div class="message-preview">
                <span v-if="chat.last_message" class="message-text">
                  {{ getLastMessageText(chat.last_message) }}
                </span>
                <span v-else class="message-text">
                  Нет сообщений
                </span>
              </div>
              
              <div class="chat-meta">
                <span v-if="chat.unread_count > 0" class="unread-badge">
                  {{ chat.unread_count > 99 ? '99+' : chat.unread_count }}
                </span>
                <span class="message-time">
                  {{ formatTime(chat.last_message_date) }}
                </span>
              </div>
            </div>
            
            <div class="chat-type">
              <span v-if="chat.type === 'p'">Личный чат</span>
              <span v-else-if="chat.type === 'g'">Группа</span>
              <span v-else>Канал</span>
            </div>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted, onUnmounted } from 'vue'
import { useRouter } from 'vue-router'
import api from '../api'
import { API_URL } from '../conf'
import { useWebSocketStore } from '../stores/ws'
import NavBar from '../components/NavBar.vue'

const router = useRouter()
const chats = ref([])
const wsStore = useWebSocketStore()

const processedMessages = new Set()

const isOnline = (login) => {
  if (!login) return false
  return wsStore.onlineUsers.includes(login)
}

const getLastMessageText = (lastMessage) => {
  if (!lastMessage) return 'Нет сообщений'
  
  if (lastMessage.type === 'text') {
    const text = lastMessage.text || ''
    return text.length > 30 ? text.substring(0, 30) + '...' : text
  }
  
  if (lastMessage.type === 'file') {
    const fileName = lastMessage.file?.file_name || 'Файл'
    return `📎 ${fileName}`
  }
  
  return 'Новое сообщение'
}

const formatTime = (timestamp) => {
  if (!timestamp) return ''
  const date = new Date(timestamp)
  const now = new Date()
  const diffMs = now - date
  const diffMins = Math.floor(diffMs / 60000)
  const diffHours = Math.floor(diffMs / 3600000)
  const diffDays = Math.floor(diffMs / 86400000)
  
  if (diffMins < 1) return 'только что'
  if (diffMins < 60) return `${diffMins} мин назад`
  if (diffHours < 24) return `${diffHours} ч назад`
  if (diffDays === 1) return 'вчера'
  if (diffDays < 7) return `${diffDays} дн назад`
  
  return date.toLocaleDateString('ru-RU', { day: '2-digit', month: '2-digit' })
}

const loadChats = async () => {
  try {
    const { data } = await api('/chats/', { method: 'GET' })
    
    if (data.status === 'ok') {
      chats.value = data.chats
    }
    
  } catch (error) {
    alert('Ошибка:', error)
  }
}

const openChat = (chatUuid) => {
  router.push(`/chat/${chatUuid}`)
}

const goToCreateChat = () => {
  router.push('/create_chat')
}

const updateChatOnNewMessage = (chatUuid, message) => {
  const messageKey = `${chatUuid}_${message.id}`
  if (processedMessages.has(messageKey)) {
    return
  }
  
  processedMessages.add(messageKey)
  
  if (processedMessages.size > 100) {
    const iterator = processedMessages.values()
    for (let i = 0; i < 50; i++) {
      processedMessages.delete(iterator.next().value)
    }
  }
  
  const chatIndex = chats.value.findIndex(c => c.uuid === chatUuid)
  if (chatIndex !== -1) {
    const chat = chats.value[chatIndex]
    
    chat.last_message = message
    chat.last_message_date = message.created_at
    
    const currentUser = localStorage.getItem('login')
    if (message.user_login !== currentUser) {
      chat.unread_count = (chat.unread_count || 0) + 1
    }
    
    const updatedChat = { ...chat }
    chats.value.splice(chatIndex, 1)
    chats.value.unshift(updatedChat)
  }
}

const handleWebSocketMessage = (data) => {
  if (data.type === 'new_message') {
    if (data.chat_uuid && data.message) {
      updateChatOnNewMessage(data.chat_uuid, data.message)
    }
  }
  
  if (data.type === 'chat_created') {
    const newChat = {
      uuid: data.chat.uuid,
      type: data.chat.type,
      name: data.chat.name,
      image: data.chat.image,
      other_user: {
        login: data.chat.other_user_login,
        full_name: data.chat.other_user_full_name,
        image: data.chat.other_user_image
      },
      last_message: null,
      last_message_date: null,
      unread_count: 0,
      role: 'm'
    }
    chats.value.unshift(newChat)
  }
  
  if (data.type === 'chat_deleted') {
    chats.value = chats.value.filter(c => c.uuid !== data.chat_uuid)
  }
  
  if (data.type === 'chat_updated') {
    const index = chats.value.findIndex(c => c.uuid === data.chat_uuid)
    if (index !== -1) {
      if (data.name) chats.value[index].name = data.name
      if (data.image) chats.value[index].image = data.image
    }
  }
  
  if (data.type === 'user_removed') {
    chats.value = chats.value.filter(c => c.uuid !== data.chat_uuid)
  }
  
  if (data.type === 'user_added') {
    if (!chats.value.find(c => c.uuid === data.chat.uuid)) {
      chats.value.unshift(data.chat)
    }
  }
}

const connectWebSocket = () => {
  const token = localStorage.getItem('token')
  if (token) {
    wsStore.connect(token)
    wsStore.connectChats(token, handleWebSocketMessage)
  }
}

onMounted(async () => {
  await loadChats()
  connectWebSocket()
})

onUnmounted(() => {
  wsStore.disconnectChats()
  processedMessages.clear()
})
</script>

<style scoped>
* {
  margin: 0;
  padding: 0;
  box-sizing: border-box;
}

.chats-page {
  min-height: 100vh;
  background: #f5f7fa;
}

.chats-container {
  max-width: 800px;
  margin: 0 auto;
  padding: 24px;
}

.chats-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 24px;
}

.chats-header h1 {
  font-size: 28px;
  font-weight: 600;
  color: #1a1a1a;
}

.create-btn {
  background: #3b82f6;
  color: white;
  border: none;
  border-radius: 8px;
  padding: 8px 16px;
  font-size: 14px;
  font-weight: 500;
  cursor: pointer;
  transition: background 0.2s;
}

.create-btn:hover {
  background: #2563eb;
}

.empty-state {
  text-align: center;
  padding: 60px 20px;
  color: #6c757d;
  font-size: 14px;
}

.chats-list {
  display: flex;
  flex-direction: column;
  gap: 8px;
}

.chat-item {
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

.chat-item:hover {
  background: #f8fafc;
  border-color: #3b82f6;
  transform: translateX(4px);
}

.chat-avatar {
  position: relative;
  flex-shrink: 0;
}

.avatar-image {
  width: 56px;
  height: 56px;
  border-radius: 50%;
  overflow: hidden;
}

.avatar-image img {
  width: 100%;
  height: 100%;
  object-fit: cover;
}

.online-indicator {
  position: absolute;
  bottom: 2px;
  right: 2px;
  width: 12px;
  height: 12px;
  background: #22c55e;
  border-radius: 50%;
  border: 2px solid white;
}

.chat-info {
  flex: 1;
  min-width: 0;
}

.chat-name {
  font-weight: 600;
  color: #1a1a1a;
  margin-bottom: 6px;
  font-size: 16px;
  display: flex;
  align-items: center;
  gap: 8px;
  flex-wrap: wrap;
}

.online-status {
  font-size: 11px;
  font-weight: normal;
  color: #22c55e;
}

.offline-status {
  font-size: 11px;
  font-weight: normal;
  color: #9ca3af;
}

.chat-preview {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 6px;
}

.message-preview {
  flex: 1;
  overflow: hidden;
}

.message-text {
  font-size: 13px;
  color: #6c757d;
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
}

.chat-meta {
  display: flex;
  align-items: center;
  gap: 8px;
  flex-shrink: 0;
}

.unread-badge {
  background: #3b82f6;
  color: white;
  border-radius: 12px;
  padding: 2px 8px;
  font-size: 11px;
  font-weight: 600;
  min-width: 20px;
  text-align: center;
}

.message-time {
  font-size: 11px;
  color: #9ca3af;
  white-space: nowrap;
}

.chat-type {
  font-size: 11px;
  color: #9ca3af;
}

@media (max-width: 768px) {
  .chats-container {
    padding: 16px;
  }

  .chats-header h1 {
    font-size: 24px;
  }

  .create-btn {
    padding: 6px 12px;
    font-size: 13px;
  }

  .avatar-image {
    width: 48px;
    height: 48px;
  }

  .chat-item {
    padding: 12px;
  }

  .chat-name {
    font-size: 14px;
  }

  .message-text {
    font-size: 12px;
  }
}

@media (max-width: 480px) {
  .chats-header {
    margin-bottom: 16px;
  }

  .chats-header h1 {
    font-size: 20px;
  }

  .avatar-image {
    width: 44px;
    height: 44px;
  }

  .chat-item {
    gap: 12px;
    padding: 10px;
  }
}
</style>