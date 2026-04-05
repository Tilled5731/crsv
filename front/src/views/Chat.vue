<template>
  <div class="chat-page">
    <NavBar />
    <ChatBar :uuid="chatUuid" :chatType="chatType" :userRole="userRole" />
    
    <div v-if="loading" class="loading-state">
      <p>Загрузка...</p>
    </div>
    
    <div v-else class="chat-container">
      <div class="chat-header">
        <h1>{{ chatName }}</h1>
        <span v-if="chatType === 'p' && otherUserLogin" class="user-status">
          <span v-if="isOnline(otherUserLogin)" class="online-status">онлайн</span>
          <span v-else class="offline-status">офлайн</span>
        </span>
      </div>
      
      <div class="messages-container" ref="messagesContainer">
        <template v-for="msg in messages" :key="msg.id">

          <div 
            v-if="hasNewMessages && msg.id === firstNewMessageId" 
            class="new-messages-separator"
          >
            Новые сообщения
          </div>

          <div 
            :data-id="msg.id"
            :class="['message', msg.user_login === currentUser ? 'my-message' : 'other-message']"
          >
            <div v-if="msg.reply_to && msg.reply_to !== 0" class="forwarded-message">
              <div class="forwarded-header">
                Переслано от {{ getMessageAuthor(msg.reply_to) }}
              </div>
              <div class="forwarded-content">
                {{ getMessageText(msg.reply_to) }}
              </div>
            </div>
            
            <div class="message-header">
              <span class="username">{{ msg.user_full_name || msg.user_login }}</span>
              <span class="time">{{ msg.formatted_date || formatDateTime(msg.created_at) }}</span>
              
              <div class="message-actions">
                <button 
                  v-if="!(chatType === 'c' && userRole !== 'a')" 
                  @click="startReply(msg)" 
                  class="action-btn"
                >
                  <img src="/icons/reply.svg" alt="reply" />
                </button>

                <button @click="startForward(msg)" class="action-btn">
                  <img src="/icons/forward.svg" alt="forward" />
                </button>

                <button 
                  v-if="msg.user_login === currentUser && msg.type === 'text'" 
                  @click="startEditMessage(msg)" 
                  class="action-btn"
                >
                  <img src="/icons/edit.svg" alt="edit" />
                </button>

                <button 
                  v-if="msg.user_login === currentUser" 
                  @click="deleteMessage(msg.id)" 
                  class="action-btn"
                >
                  <img src="/icons/delete.svg" alt="delete" />
                </button>
              </div>
            </div>
            
            <div v-if="msg.answer_to && msg.answer_to !== 0" class="reply-to-message">
              <div class="reply-header">
                Ответ на сообщение от {{ getMessageAuthor(msg.answer_to) }}
              </div>
              <div class="reply-content">
                {{ getMessageText(msg.answer_to) }}
              </div>
            </div>
            
            <div v-if="editingMessageId === msg.id" class="edit-mode">
              <input 
                type="text" 
                v-model="editText" 
                @keyup.enter="saveEditMessage(msg.id)"
                @keyup.esc="cancelEdit"
                autofocus
              />
              <button @click="saveEditMessage(msg.id)" class="save-btn">Сохранить</button>
              <button @click="cancelEdit" class="cancel-btn">Отмена</button>
            </div>
            
            <div v-else>
              <div v-if="msg.type === 'text'" class="message-text">
                {{ msg.text }}
              </div>
              <div v-else-if="msg.type === 'file'" class="message-file">
                <a :href="`${API_URL}/media/${msg.file.path}`" :download="msg.file.file_name">
                  {{ msg.file.file_name }}
                  <span class="file-size">({{ formatFileSize(msg.file.file_size) }})</span>
                </a>
              </div>
            </div>
          </div>

        </template>

        <div v-if="messages.length === 0" class="empty-chat">
          <p>Нет сообщений</p>
        </div>
      </div>
      
      <div v-if="replyToMessage" class="reply-indicator">
        <div class="reply-info">
          Ответ на сообщение от {{ replyToMessage.user_full_name || replyToMessage.user_login }}
          <span class="reply-text">{{ getShortText(replyToMessage.text) }}</span>
        </div>
        <button @click="cancelReply" class="cancel-reply-btn">Отмена</button>
      </div>
      
      <div v-if="forwardMessage" class="forward-indicator">
        <div class="forward-info">
          Пересылается сообщение от {{ forwardMessage.user_full_name || forwardMessage.user_login }}
          <span class="forward-text">{{ getShortText(forwardMessage.text) }}</span>
        </div>
        <button @click="cancelForward" class="cancel-forward-btn">Отмена</button>
      </div>
      
      <div v-if="!(chatType === 'c' && userRole !== 'a')" class="message-form">
        <input 
          type="text" 
          v-model="newMessage" 
          @keyup.enter="sendMessage"
          placeholder="Введите сообщение"
          :disabled="sending"
        />
        <input 
          type="file" 
          ref="fileInput"
          @change="handleFileSelect"
          style="display: none"
        />
        <button @click="selectFile" :disabled="sending" class="attach-btn">
          Файл
        </button>
        <button @click="sendMessage" :disabled="sending || (!newMessage && !selectedFile)" class="send-btn">
          {{ sending ? 'Отправка...' : 'Отправить' }}
        </button>
      </div>
      
      <div v-else class="info-message">
        <p>Только администраторы могут отправлять сообщения в этот канал</p>
      </div>
      
      <div v-if="selectedFile" class="file-preview">
        <span>{{ selectedFileName }}</span>
        <button @click="clearFile" class="clear-file-btn">Удалить</button>
      </div>
    </div>
    
    <ForwardChatSelector 
      :visible="showForwardModal"
      :chats="allChats"
      :currentChatUuid="chatUuid"
      @close="closeForwardModal"
      @select="handleForwardSelect"
    />
  </div>
</template>

<script setup>
import { ref, onMounted, onUnmounted, nextTick, computed } from 'vue'
import { useRoute } from 'vue-router'
import NavBar from '../components/NavBar.vue'
import ChatBar from '../components/ChatBar.vue'
import { useWebSocket } from '../composables/useWS'
import { API_URL } from '../conf'
import api from '../api'
import ForwardChatSelector from '../components/ForwardChatSelector.vue'

const route = useRoute()
const chatUuid = route.params.uuid
const chatName = ref('')
const chatType = ref('')
const userRole = ref('')
const otherUserLogin = ref('')
const loading = ref(true)
const messages = ref([])
const newMessage = ref('')
const selectedFile = ref(null)
const selectedFileName = ref('')
const sending = ref(false)
const currentUser = localStorage.getItem('login')
const fileInput = ref(null)
const messagesContainer = ref(null)
const lastReadMessageId = ref(null)
const firstNewMessageId = ref(null)
const hasNewMessages = ref(false)
const initialLastReadId = ref(null)

const editingMessageId = ref(null)
const editText = ref('')

const replyToMessage = ref(null)
const forwardMessage = ref(null)
const showForwardModal = ref(false)
const allChats = ref([])

const messageCache = ref({})

const { wsStore, ensureConnection } = useWebSocket()

let chatRoomWs = null

const connectChatRoom = () => {
  const token = localStorage.getItem('token')
  if (!token) return
  
  const wsUrl = `${API_URL.replace('http', 'ws')}/ws/chat/${chatUuid}/?token=${token}`
  chatRoomWs = new WebSocket(wsUrl)
  
  chatRoomWs.onopen = () => {

  }
  
  chatRoomWs.onmessage = async (event) => {
    const data = JSON.parse(event.data)
    
    if (data.type === 'new_message') {
      const newMsg = data.message
      newMsg.formatted_date = formatDateTime(newMsg.created_at)
      
      const isMyMessage = newMsg.user_login === currentUser
      
      newMsg.is_new = !isMyMessage
      newMsg.is_read = isMyMessage
      
      messages.value.push(newMsg)
      messageCache.value[newMsg.id] = newMsg
      
      if (isMyMessage) {
        scrollToBottom()
      }
      
      if (!isMyMessage) {
        await markMessagesAsRead(newMsg.id)
        lastReadMessageId.value = newMsg.id
        if (initialLastReadId.value === null || newMsg.id > initialLastReadId.value) {
          initialLastReadId.value = newMsg.id
        }
        
        if (!hasNewMessages.value) {
          hasNewMessages.value = true
          if (!firstNewMessageId.value) {
            firstNewMessageId.value = newMsg.id
          }
        }
      } else {
        lastReadMessageId.value = newMsg.id
        if (initialLastReadId.value === null || newMsg.id > initialLastReadId.value) {
          initialLastReadId.value = newMsg.id
        }
      }
    }
    
    if (data.type === 'edit_message') {
      const idx = messages.value.findIndex(m => m.id === data.message_id)
      if (idx !== -1) {
        messages.value[idx].text = data.text
      }
    }
    
    if (data.type === 'delete_message') {
      messages.value = messages.value.filter(m => m.id !== data.message_id)
    }
  }
  
  chatRoomWs.onclose = () => {

  }
  
  chatRoomWs.onerror = (error) => {
    alert('WebSocket чата ошибка:', error)
  }
}

const isOnline = (login) => {
  if (!login) return false
  return wsStore.onlineUsers.includes(login)
}

const getShortText = (text) => {
  if (!text) return ''
  return text.length > 50 ? text.substring(0, 50) + '...' : text
}

const markMessagesAsRead = async (messageId) => {
  if (!messageId) return
  
  try {
    const { data } = await api(`/chats/${chatUuid}/mark_read/`, {
      method: 'POST',
      body: JSON.stringify({ last_read_id: messageId })
    })
  } catch (error) {
    alert('Ошибка:', error)
  }
}

const formatDateTime = (timestamp) => {
  const date = new Date(timestamp)
  const now = new Date()
  const today = new Date(now.getFullYear(), now.getMonth(), now.getDate())
  const msgDate = new Date(date.getFullYear(), date.getMonth(), date.getDate())
  
  if (msgDate.getTime() === today.getTime()) {
    return date.toLocaleTimeString('ru-RU', { hour: '2-digit', minute: '2-digit' })
  } else {
    return date.toLocaleDateString('ru-RU', { day: '2-digit', month: '2-digit' }) + ' ' + 
           date.toLocaleTimeString('ru-RU', { hour: '2-digit', minute: '2-digit' })
  }
}

const formatFileSize = (bytes) => {
  if (bytes < 1024) return bytes + ' Б'
  if (bytes < 1024 * 1024) return (bytes / 1024).toFixed(1) + ' КБ'
  return (bytes / (1024 * 1024)).toFixed(1) + ' МБ'
}

const getMessageAuthor = (messageId) => {
  const msg = messageCache.value[messageId]
  if (!msg) {
    return 'Удалено'
  }
  
  if (!msg.user_login && !msg.user_full_name) {
    return 'Удалено'
  }
  
  if (msg.chat_type === 'c') {
    return msg.chat_name || `Канал #${messageId}`
  }
  
  return msg.user_full_name || msg.user_login || `#${messageId}`
}

const getMessageText = (messageId) => {
  const msg = messageCache.value[messageId]
  if (!msg) {
    return 'Сообщение было удалено'
  }
  
  if (msg.type === 'text') {
    if (!msg.text) {
      return 'Сообщение было удалено'
    }
    return getShortText(msg.text)
  }
  
  if (msg.type === 'file') {
    if (!msg.file || !msg.file.file_name) {
      return '[Файл был удалён]'
    }
    return `[Файл: ${msg.file.file_name}]`
  }
  
  return 'Сообщение'
}

const loadMessageToCache = async (messageId) => {
  if (!messageId || messageId === 0) return null
  if (messageCache.value[messageId]) return messageCache.value[messageId]
  
  try {
    const { data } = await api(`/messages/${messageId}/`, { method: 'GET' })
    if (data.status === 'ok') {
      const msgData = data.message
      msgData.chat_type = data.chat_type
      msgData.chat_name = data.chat_name
      messageCache.value[messageId] = msgData
      return msgData
    }
  } catch (error) {
    alert('Ошибка загрузки сообщения:', error)
  }
  return null
}

const loadAllChats = async () => {
  try {
    const { data } = await api('/chats/', { method: 'GET' })
    if (data.status === 'ok') {
      allChats.value = data.chats
    }
  } catch (error) {
    alert('Ошибка загрузки чатов:', error)
  }
}

const scrollToBottom = () => {
  nextTick(() => {
    if (messagesContainer.value) {
      messagesContainer.value.scrollTop = messagesContainer.value.scrollHeight
    }
  })
}

const selectFile = () => {
  fileInput.value.click()
}

const handleFileSelect = (event) => {
  const file = event.target.files[0]
  if (file) {
    selectedFile.value = file
    selectedFileName.value = file.name
  }
}

const clearFile = () => {
  selectedFile.value = null
  selectedFileName.value = ''
  if (fileInput.value) fileInput.value.value = ''
}

const loadMessages = async () => {
  try {
    const { data } = await api(`/chats/${chatUuid}/messages/`, {
      method: 'GET'
    })
    
    if (data.status === 'ok') {
      messages.value = data.messages
      lastReadMessageId.value = data.last_read_id
      
      if (initialLastReadId.value === null) {
        initialLastReadId.value = lastReadMessageId.value
      }
      
      const compareId = initialLastReadId.value
      if (compareId) {
        const firstNew = messages.value.find(msg => msg.id > compareId)
        firstNewMessageId.value = firstNew ? firstNew.id : null
        hasNewMessages.value = !!firstNew
      } else {
        firstNewMessageId.value = messages.value.length > 0 ? messages.value[0].id : null
        hasNewMessages.value = messages.value.length > 0
      }
      
      for (const msg of messages.value) {
        messageCache.value[msg.id] = msg
        if (msg.answer_to && msg.answer_to !== 0) {
          await loadMessageToCache(msg.answer_to)
        }
        if (msg.reply_to && msg.reply_to !== 0) {
          await loadMessageToCache(msg.reply_to)
        }
      }
      
      await nextTick()
      
      if (hasNewMessages.value && firstNewMessageId.value) {
        scrollToNewMessage()
      } else {
        scrollToBottom()
      }
      
      if (messages.value.length > 0 && lastReadMessageId.value !== messages.value[messages.value.length - 1].id) {
        const lastMsg = messages.value[messages.value.length - 1]
        await markMessagesAsRead(lastMsg.id)
      }
    }
  } catch (error) {
    alert('Ошибка загрузки сообщений:', error)
  }
}

const scrollToNewMessage = () => {
  nextTick(() => {
    if (!messagesContainer.value || !firstNewMessageId.value) return
    
    const newMessageElement = messagesContainer.value.querySelector(`.message[data-id="${firstNewMessageId.value}"]`)
    if (newMessageElement) {
      newMessageElement.scrollIntoView({ behavior: 'smooth', block: 'center' })
    } else {
      const separator = messagesContainer.value.querySelector('.new-messages-separator')
      if (separator) {
        separator.scrollIntoView({ behavior: 'smooth', block: 'center' })
      } else {
        scrollToBottom()
      }
    }
  })
}

const sendMessage = async () => {
  if (!newMessage.value && !selectedFile.value) return
  
  if (selectedFile.value) {
    sending.value = true
    try {
      const formData = new FormData()
      formData.append('text', newMessage.value || '')
      formData.append('file', selectedFile.value)
      if (replyToMessage.value) formData.append('answer_to', replyToMessage.value.id)
      if (forwardMessage.value) formData.append('reply_to', forwardMessage.value.id)
      
      const token = localStorage.getItem('token')
      const response = await fetch(`${API_URL}/api/chats/${chatUuid}/send_message/`, {
        method: 'POST',
        headers: { 'Authorization': `Bearer ${token}` },
        body: formData
      })
      const data = await response.json()
      
      const newToken = response.headers.get('new_token')
      if (newToken) {
        localStorage.setItem('token', newToken)
      }
      
      if (data.status === 'ok') {
        newMessage.value = ''
        clearFile()
        cancelReply()
        cancelForward()
      } else {
        alert(data.error || 'Ошибка отправки')
      }
    } catch (error) {
      alert('Ошибка соединения с сервером')
    } finally {
      sending.value = false
    }
    return
  }
  
  if (chatRoomWs && chatRoomWs.readyState === WebSocket.OPEN) {
    const msgData = {
      action: 'new_message',
      text: newMessage.value,
      answer_to: replyToMessage.value ? replyToMessage.value.id : 0,
      reply_to: forwardMessage.value ? forwardMessage.value.id : 0
    }
    chatRoomWs.send(JSON.stringify(msgData))
    
    newMessage.value = ''
    cancelReply()
    cancelForward()
  } else {
    sending.value = true
    try {
      const formData = new FormData()
      formData.append('text', newMessage.value)
      if (replyToMessage.value) formData.append('answer_to', replyToMessage.value.id)
      if (forwardMessage.value) formData.append('reply_to', forwardMessage.value.id)
      
      const token = localStorage.getItem('token')
      const response = await fetch(`${API_URL}/api/chats/${chatUuid}/send_message/`, {
        method: 'POST',
        headers: { 'Authorization': `Bearer ${token}` },
        body: formData
      })
      const data = await response.json()
      
      const newToken = response.headers.get('new_token')
      if (newToken) {
        localStorage.setItem('token', newToken)
      }
      
      if (data.status === 'ok') {
        newMessage.value = ''
        cancelReply()
        cancelForward()
      } else {
        alert(data.error || 'Ошибка отправки')
      }
    } catch (error) {
      alert('Ошибка соединения с сервером')
    } finally {
      sending.value = false
    }
  }
}

const startReply = (msg) => {
  replyToMessage.value = msg
  forwardMessage.value = null
  document.querySelector('.message-form input')?.focus()
}

const cancelReply = () => {
  replyToMessage.value = null
}

const startForward = (msg) => {
  forwardMessage.value = msg
  replyToMessage.value = null
  showForwardModal.value = true
}

const cancelForward = () => {
  forwardMessage.value = null
}

const closeForwardModal = () => {
  showForwardModal.value = false
  forwardMessage.value = null
}

const handleForwardSelect = async (targetChat) => {
  if (!forwardMessage.value) return
  
  try {
    const formData = new FormData()
    
    if (forwardMessage.value.type === 'text') {
      formData.append('text', ' ')
    } else if (forwardMessage.value.type === 'file') {
      formData.append('text', ' ')
      formData.append('forwarded_file_path', forwardMessage.value.file.path)
      formData.append('forwarded_file_name', forwardMessage.value.file.file_name)
      formData.append('forwarded_file_size', forwardMessage.value.file.file_size)
      formData.append('forwarded_file_type', forwardMessage.value.file.type)
    }
    
    formData.append('reply_to', forwardMessage.value.id)
    
    const token = localStorage.getItem('token')
    const response = await fetch(`${API_URL}/api/chats/${targetChat.uuid}/send_message/`, {
      method: 'POST',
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
    
    if (data.status === 'ok') {
      alert('Сообщение переслано')
      forwardMessage.value = null
      showForwardModal.value = false
    } else {
      alert(data.error || 'Ошибка пересылки')
    }
  } catch (error) {
    alert('Ошибка соединения с сервером')
  }
}

const startEditMessage = (msg) => {
  editingMessageId.value = msg.id
  editText.value = msg.text
}

const cancelEdit = () => {
  editingMessageId.value = null
  editText.value = ''
}

const saveEditMessage = async (messageId) => {
  if (!editText.value.trim()) {
    alert('Текст не может быть пустым')
    return
  }
  
  if (chatRoomWs && chatRoomWs.readyState === WebSocket.OPEN) {
    const editData = {
      action: 'edit_message',
      message_id: messageId,
      new_text: editText.value.trim()
    }
    chatRoomWs.send(JSON.stringify(editData))
    cancelEdit()
  } else {
    try {
      const { data } = await api(`/messages/${messageId}/edit/`, {
        method: 'PUT',
        body: JSON.stringify({ text: editText.value.trim() })
      })
      if (data.status === 'ok') {
        const idx = messages.value.findIndex(m => m.id === messageId)
        if (idx !== -1) messages.value[idx].text = editText.value.trim()
        cancelEdit()
      } else {
        alert(data.error || 'Ошибка редактирования')
      }
    } catch (error) {
      alert('Ошибка соединения с сервером')
    }
  }
}

const deleteMessage = async (messageId) => {
  if (!confirm('Удалить сообщение?')) return
  
  if (chatRoomWs && chatRoomWs.readyState === WebSocket.OPEN) {
    const deleteData = {
      action: 'delete_message',
      message_id: messageId
    }
    chatRoomWs.send(JSON.stringify(deleteData))
  } else {
    try {
      const { data } = await api(`/messages/${messageId}/delete/`, {
        method: 'DELETE'
      })
      if (data.status === 'ok') {
        messages.value = messages.value.filter(m => m.id !== messageId)
      } else {
        alert(data.error || 'Ошибка удаления')
      }
    } catch (error) {
      alert('Ошибка соединения с сервером')
    }
  }
}

const loadChat = async () => {
  try {
    const { data } = await api(`/chats/${chatUuid}/`, {
      method: 'GET'
    })
    
    if (data.status === 'ok') {
      chatName.value = data.chat.name
      chatType.value = data.chat.type
      userRole.value = data.chat.role
      
      if (chatType.value === 'p') {
        const { data: chatData } = await api(`/chats/${chatUuid}/`, { method: 'GET' })
        if (chatData.status === 'ok') {
          const { data: membersData } = await api(`/chats/${chatUuid}/users/`, { method: 'GET' })
          if (membersData.status === 'ok') {
            const other = membersData.users.find(u => u.login !== currentUser)
            if (other) {
              otherUserLogin.value = other.login
            }
          }
        }
      }
    }
  } catch (error) {
    alert('Ошибка:', error)
  } finally {
    loading.value = false
  }
}

onMounted(async () => {
  await loadChat()
  await loadMessages()
  await loadAllChats()
  connectChatRoom()
  ensureConnection()
})

onUnmounted(() => {
  if (chatRoomWs) {
    chatRoomWs.close()
  }
})
</script>

<style scoped>
* {
  margin: 0;
  padding: 0;
  box-sizing: border-box;
}

.chat-page {
  min-height: 100vh;
  background: #f5f7fa;
}

.loading-state {
  text-align: center;
  padding: 60px 20px;
  color: #6c757d;
}

.chat-container {
  max-width: 1000px;
  margin: 0 auto;
  padding: 24px;
}

.chat-header {
  display: flex;
  align-items: center;
  gap: 16px;
  margin-bottom: 24px;
  padding-bottom: 16px;
  border-bottom: 1px solid #e5e7eb;
}

.chat-header h1 {
  font-size: 28px;
  font-weight: 600;
  color: #1a1a1a;
}

.user-status {
  font-size: 13px;
}

.online-status {
  color: #22c55e;
  font-weight: 500;
}

.offline-status {
  color: #9ca3af;
}

.messages-container {
  height: 500px;
  overflow-y: auto;
  padding: 20px;
  background: white;
  border-radius: 16px;
  border: 1px solid #e5e7eb;
  margin-bottom: 20px;
}

.message {
  margin-bottom: 16px;
  padding: 12px 16px;
  border-radius: 12px;
  max-width: 70%;
  word-wrap: break-word;
}

.my-message {
  background: #2a7cff;
  color: white;
  margin-left: auto;
}

.other-message {
  background: white;
  border: 1px solid #e5e7eb;
  margin-right: auto;
}

.message-header {
  font-size: 12px;
  margin-bottom: 6px;
  display: flex;
  align-items: center;
  gap: 12px;
  flex-wrap: wrap;
}

.my-message .username {
  color: #bfdbfe;
}

.other-message .username {
  color: #3b82f6;
  font-weight: 600;
}

.time {
  color: #9ca3af;
  font-size: 10px;
}

.message-actions {
  display: flex;
  gap: 8px;
}

.action-btn {
  background: none;
  border: none;
  cursor: pointer;
  font-size: 11px;
  padding: 2px 6px;
  border-radius: 4px;
  opacity: 0.6;
  transition: opacity 0.2s;
}

.my-message .action-btn {
  color: #bfdbfe;
}

.other-message .action-btn {
  color: #6c757d;
}

.action-btn:hover {
  opacity: 1;
}

.message-text {
  font-size: 14px;
  line-height: 1.4;
  word-wrap: break-word;
  white-space: pre-wrap;
}

.message-file a {
  color: inherit;
  text-decoration: none;
}

.message-file a:hover {
  text-decoration: underline;
}

.file-size {
  font-size: 10px;
  opacity: 0.7;
}

.reply-to-message,
.forwarded-message {
  background: rgba(0, 0, 0, 0.05);
  border-left: 3px solid #3b82f6;
  padding: 6px 10px;
  margin-bottom: 8px;
  border-radius: 6px;
  font-size: 11px;
}

.my-message .reply-to-message,
.my-message .forwarded-message {
  background: rgba(255, 255, 255, 0.1);
}

.reply-header,
.forwarded-header {
  margin-bottom: 4px;
  font-weight: 500;
  font-size: 10px;
}

.reply-content,
.forwarded-content {
  font-style: italic;
  word-wrap: break-word;
}

.edit-mode {
  display: flex;
  gap: 8px;
  margin-top: 8px;
}

.edit-mode input {
  flex: 1;
  padding: 8px 12px;
  border: 1px solid #d1d5db;
  border-radius: 8px;
  font-size: 14px;
}

.save-btn,
.cancel-btn {
  padding: 6px 12px;
  border: none;
  border-radius: 6px;
  cursor: pointer;
  font-size: 12px;
}

.save-btn {
  background: #22c55e;
  color: white;
}

.cancel-btn {
  background: #ef4444;
  color: white;
}

.empty-chat {
  text-align: center;
  padding: 60px 20px;
  color: #9ca3af;
}

.reply-indicator,
.forward-indicator {
  background: white;
  border-radius: 12px;
  padding: 12px 16px;
  margin-bottom: 12px;
  display: flex;
  justify-content: space-between;
  align-items: center;
  border: 1px solid #e5e7eb;
}

.reply-info,
.forward-info {
  flex: 1;
  font-size: 13px;
  color: #6c757d;
}

.reply-text,
.forward-text {
  font-style: italic;
  margin-left: 8px;
  color: #1a1a1a;
}

.cancel-reply-btn,
.cancel-forward-btn {
  background: none;
  border: none;
  cursor: pointer;
  font-size: 12px;
  color: #ef4444;
  padding: 4px 8px;
}

.message-form {
  display: flex;
  gap: 12px;
  margin-top: 20px;
}

@media (max-width: 480px) {
  .message-form {
    flex-direction: column;
  }

  .message-form input[type="text"] {
    width: 100%;
  }

  .attach-btn,
  .send-btn {
    width: 100%;
  }
}

.message-form input[type="text"] {
  flex: 1;
  padding: 12px 16px;
  border: 1px solid #d1d5db;
  border-radius: 12px;
  font-size: 14px;
  transition: all 0.2s;
}

.message-form input[type="text"]:focus {
  outline: none;
  border-color: #3b82f6;
  box-shadow: 0 0 0 3px rgba(59, 130, 246, 0.1);
}

.attach-btn,
.send-btn {
  padding: 12px 20px;
  border: none;
  border-radius: 12px;
  font-size: 14px;
  font-weight: 500;
  cursor: pointer;
  transition: all 0.2s;
}

.attach-btn {
  background: #f59e0b;
  color: white;
}

.attach-btn:hover:not(:disabled) {
  background: #d97706;
}

.send-btn {
  background: #3b82f6;
  color: white;
}

.send-btn:hover:not(:disabled) {
  background: #2563eb;
}

.message-form button:disabled {
  opacity: 0.5;
  cursor: not-allowed;
}

.info-message {
  text-align: center;
  padding: 20px;
  background: #fef2f2;
  border-radius: 12px;
  color: #dc2626;
  font-size: 14px;
}

.file-preview {
  margin-top: 12px;
  padding: 10px 16px;
  background: #fef3c7;
  border-radius: 8px;
  display: flex;
  justify-content: space-between;
  align-items: center;
  font-size: 13px;
}

.clear-file-btn {
  background: none;
  border: none;
  cursor: pointer;
  color: #dc2626;
  font-size: 12px;
  padding: 4px 8px;
}

.new-messages-separator {
  text-align: center;
  margin: 16px 0;
  padding: 8px;
  font-size: 12px;
  color: #ef4444;
  background: #fee2e2;
  border-radius: 8px;
  font-weight: 500;
}

.action-btn img {
  width: 14px;
  height: 14px;
  display: block;
}

@media (max-width: 768px) {
  .chat-container {
    padding: 16px;
  }

  .chat-header h1 {
    font-size: 22px;
  }

  .message {
    max-width: 85%;
  }

  .message-actions {
    opacity: 1;
  }

  .attach-btn,
  .send-btn {
    padding: 10px 16px;
    font-size: 13px;
  }
}

@media (max-width: 480px) {
  .messages-container {
    height: 400px;
  }

  .message {
    max-width: 90%;
  }

  .message-header {
    flex-direction: column;
    align-items: flex-start;
    gap: 4px;
  }
}
</style>