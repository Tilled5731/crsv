<template>
  <div class="chat-bar">
    <div class="bar-container">
      <!-- Десктопная версия -->
      <div class="bar-links desktop-only">
        <router-link :to="`/chat/${uuid}`" class="bar-link">Чат</router-link>
        
        <router-link 
          v-if="chatType !== 'p' && isAdmin" 
          :to="`/chat/${uuid}/edit`"
          class="bar-link"
        >
          Редактировать
        </router-link>
        
        <router-link 
          v-if="chatType !== 'p'" 
          :to="`/chat/${uuid}/users`"
          class="bar-link"
        >
          Участники
        </router-link>
        
        <router-link 
          v-if="(chatType === 'g' || chatType === 'c') && isAdmin" 
          :to="`/chat/${uuid}/add_users`"
          class="bar-link"
        >
          Добавить
        </router-link>
        
        <button 
          v-if="(chatType !== 'p' && isAdmin) || (chatType === 'p')" 
          @click="deleteChat"
          class="bar-btn delete-btn"
        >
          Удалить
        </button>
        
        <button 
          v-if="(chatType === 'g' && !isAdmin) || (chatType === 'c' && !isAdmin)" 
          @click="leaveChat"
          class="bar-btn leave-btn"
        >
          Покинуть
        </button>
        
        <div v-if="chatType === 'c'" class="invite-section">
          <span class="invite-link">{{ inviteLink }}</span>
          <button @click="copyInviteLink" class="copy-btn">
            Копировать
          </button>
        </div>
      </div>

      <div class="mobile-controls mobile-only">
        <button @click="openModal" class="menu-btn">
          Управление чатом
        </button>
      </div>

      <div v-if="showModal" class="modal-overlay" @click="closeModal">
        <div class="modal-content" @click.stop>
          <div class="modal-header">
            <h3>Управление чатом</h3>
            <button @click="closeModal" class="close-btn">Закрыть</button>
          </div>
          
          <div class="modal-body">
            <router-link :to="`/chat/${uuid}`" class="modal-link" @click="closeModal">
              Чат
            </router-link>
            
            <router-link 
              v-if="chatType !== 'p' && isAdmin" 
              :to="`/chat/${uuid}/edit`"
              class="modal-link"
              @click="closeModal"
            >
              Редактировать
            </router-link>
            
            <router-link 
              v-if="chatType !== 'p'" 
              :to="`/chat/${uuid}/users`"
              class="modal-link"
              @click="closeModal"
            >
              Участники
            </router-link>
            
            <router-link 
              v-if="(chatType === 'g' || chatType === 'c') && isAdmin" 
              :to="`/chat/${uuid}/add_users`"
              class="modal-link"
              @click="closeModal"
            >
              Добавить участников
            </router-link>
            
            <div v-if="chatType === 'c'" class="modal-invite">
              <span class="modal-invite-link">{{ inviteLink }}</span>
              <button @click="copyInviteLink" class="modal-copy-btn">
                Копировать
              </button>
            </div>
            
            <button 
              v-if="(chatType !== 'p' && isAdmin) || (chatType === 'p')" 
              @click="deleteChat"
              class="modal-action-btn delete-modal-btn"
            >
              Удалить чат
            </button>
            
            <button 
              v-if="(chatType === 'g' && !isAdmin) || (chatType === 'c' && !isAdmin)" 
              @click="leaveChat"
              class="modal-action-btn leave-modal-btn"
            >
              Покинуть чат
            </button>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, computed } from 'vue'
import { useRouter } from 'vue-router'
import { API_URL } from '../conf'

const props = defineProps({
  uuid: {
    type: String,
    required: true
  },
  chatType: {
    type: String,
    required: true
  },
  userRole: {
    type: String,
    required: true
  }
})

const router = useRouter()
const showModal = ref(false)

const isAdmin = computed(() => {
  return props.userRole === 'a'
})

const inviteLink = computed(() => {
  return `${window.location.origin}/chat/${props.uuid}`
})

const openModal = () => {
  showModal.value = true
  document.body.style.overflow = 'hidden'
}

const closeModal = () => {
  showModal.value = false
  document.body.style.overflow = ''
}

const copyInviteLink = async () => {
  const link = inviteLink.value
  
  if (navigator.clipboard && navigator.clipboard.writeText) {
    try {
      await navigator.clipboard.writeText(link)
      alert('Ссылка скопирована')
      closeModal()
      return
    } catch (err) {
      alert('Ошибка копирования:', err)
    }
  }
  
  try {
    const textarea = document.createElement('textarea')
    textarea.value = link
    textarea.style.position = 'fixed'
    textarea.style.opacity = '0'
    document.body.appendChild(textarea)
    textarea.select()
    textarea.setSelectionRange(0, 99999)
    
    const success = document.execCommand('copy')
    document.body.removeChild(textarea)
    
    if (!success) {
      throw new Error('execCommand failed')
    }
    alert('Ссылка скопирована')
    closeModal()
  } catch (err) {
    alert('Не удалось скопировать ссылку: ' + link)
  }
}

const deleteChat = async () => {
  if (!confirm('Удалить чат? Это действие необратимо')) {
    return
  }
  
  closeModal()
  
  try {
    const response = await fetch(`${API_URL}/api/chats/${props.uuid}/delete/`, {
      method: 'DELETE',
      headers: {
        'Authorization': `Bearer ${localStorage.getItem('token')}`,
        'Content-Type': 'application/json'
      }
    })
    
    const data = await response.json()
    
    if (data.status === 'ok') {
      alert('Чат удалён')
      router.push('/chats')
    } else {
      alert(data.error || 'Ошибка удаления')
    }
  } catch (error) {
    alert('Ошибка соединения')
  }
}

const leaveChat = async () => {
  let confirmMessage = 'Покинуть чат?'
  if (props.chatType === 'c') {
    confirmMessage = 'Покинуть канал? Вернуться можно будет по ссылке'
  }
  
  if (!confirm(confirmMessage)) {
    return
  }
  
  closeModal()
  
  try {
    const response = await fetch(`${API_URL}/api/chats/${props.uuid}/leave/`, {
      method: 'POST',
      headers: {
        'Authorization': `Bearer ${localStorage.getItem('token')}`,
        'Content-Type': 'application/json'
      }
    })
    
    const data = await response.json()
    
    if (data.status === 'ok') {
      alert('Вы покинули чат')
      router.push('/chats')
    } else {
      alert(data.error || 'Ошибка')
    }
  } catch (error) {
    alert('Ошибка соединения')
  }
}
</script>

<style scoped>
* {
  margin: 0;
  padding: 0;
  box-sizing: border-box;
}

.chat-bar {
  background: white;
  border-bottom: 1px solid #e5e7eb;
  padding: 0 24px;
  margin-bottom: 20px;
}

.bar-container {
  max-width: 1200px;
  margin: 0 auto;
}

.desktop-only {
  display: flex;
  justify-content: space-between;
  align-items: center;
  flex-wrap: wrap;
  gap: 16px;
}

.mobile-only {
  display: none;
}

.bar-links {
  display: flex;
  gap: 24px;
  align-items: center;
  flex-wrap: wrap;
  padding: 12px 0;
}

.bar-link {
  color: #6c757d;
  text-decoration: none;
  font-size: 14px;
  font-weight: 500;
  transition: color 0.2s;
  padding: 4px 0;
}

.bar-link:hover {
  color: #3b82f6;
}

.bar-link.router-link-active {
  color: #3b82f6;
}

.bar-btn {
  border: none;
  border-radius: 6px;
  padding: 6px 14px;
  font-size: 13px;
  font-weight: 500;
  cursor: pointer;
  transition: all 0.2s;
}

.delete-btn {
  background: #dc2626;
  color: white;
}

.delete-btn:hover {
  background: #b91c1c;
}

.leave-btn {
  background: #f59e0b;
  color: white;
}

.leave-btn:hover {
  background: #d97706;
}

.invite-section {
  display: flex;
  align-items: center;
  gap: 12px;
  padding: 12px 0;
}

.invite-link {
  font-size: 12px;
  color: #6c757d;
  background: #f8fafc;
  padding: 6px 12px;
  border-radius: 6px;
  border: 1px solid #e5e7eb;
}

.copy-btn {
  background: #3b82f6;
  color: white;
  border: none;
  border-radius: 6px;
  padding: 6px 14px;
  font-size: 13px;
  font-weight: 500;
  cursor: pointer;
  transition: background 0.2s;
}

.copy-btn:hover {
  background: #2563eb;
}

/* Мобильные стили */
.menu-btn {
  width: 100%;
  background: #3b82f6;
  color: white;
  border: none;
  border-radius: 8px;
  padding: 12px;
  font-size: 14px;
  font-weight: 500;
  cursor: pointer;
  transition: background 0.2s;
}

.menu-btn:hover {
  background: #2563eb;
}

/* Модальное окно */
.modal-overlay {
  position: fixed;
  top: 0;
  left: 0;
  right: 0;
  bottom: 0;
  background: rgba(0, 0, 0, 0.5);
  display: flex;
  align-items: center;
  justify-content: center;
  z-index: 1000;
}

.modal-content {
  background: white;
  border-radius: 16px;
  width: 90%;
  max-width: 400px;
  max-height: 80vh;
  overflow-y: auto;
  animation: slideUp 0.3s ease;
}

@keyframes slideUp {
  from {
    transform: translateY(50px);
    opacity: 0;
  }
  to {
    transform: translateY(0);
    opacity: 1;
  }
}

.modal-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 20px;
  border-bottom: 1px solid #e5e7eb;
}

.modal-header h3 {
  font-size: 18px;
  font-weight: 600;
  color: #1a1a1a;
}

.close-btn {
  background: none;
  border: none;
  font-size: 14px;
  color: #6c757d;
  cursor: pointer;
  padding: 4px 8px;
}

.close-btn:hover {
  color: #1a1a1a;
}

.modal-body {
  padding: 20px;
  display: flex;
  flex-direction: column;
  gap: 12px;
}

.modal-link {
  color: #1a1a1a;
  text-decoration: none;
  font-size: 15px;
  padding: 12px;
  border-radius: 8px;
  transition: background 0.2s;
  text-align: center;
}

.modal-link:hover {
  background: #f8fafc;
}

.modal-invite {
  display: flex;
  flex-direction: column;
  gap: 10px;
  padding: 12px;
  background: #f8fafc;
  border-radius: 8px;
}

.modal-invite-link {
  font-size: 12px;
  color: #6c757d;
  word-break: break-all;
  text-align: center;
}

.modal-copy-btn {
  background: #3b82f6;
  color: white;
  border: none;
  border-radius: 6px;
  padding: 10px;
  font-size: 13px;
  font-weight: 500;
  cursor: pointer;
}

.modal-copy-btn:hover {
  background: #2563eb;
}

.modal-action-btn {
  border: none;
  border-radius: 8px;
  padding: 12px;
  font-size: 14px;
  font-weight: 500;
  cursor: pointer;
  transition: all 0.2s;
}

.delete-modal-btn {
  background: #dc2626;
  color: white;
}

.delete-modal-btn:hover {
  background: #b91c1c;
}

.leave-modal-btn {
  background: #f59e0b;
  color: white;
}

.leave-modal-btn:hover {
  background: #d97706;
}

@media (max-width: 768px) {
  .desktop-only {
    display: none;
  }
  
  .mobile-only {
    display: block;
    padding: 12px 0;
  }
  
  .chat-bar {
    padding: 0 16px;
  }
}
</style>