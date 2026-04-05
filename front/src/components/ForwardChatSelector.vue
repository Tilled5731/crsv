<template>
  <div v-if="visible" class="modal-overlay" @click.self="close">
    <div class="modal">
      <div class="modal-header">
        <h3>Переслать сообщение</h3>
        <button @click="close" class="close-btn">✖</button>
      </div>
      
      <div class="modal-body">
        <input 
          type="text" 
          v-model="searchQuery" 
          placeholder="Поиск чатов..."
          class="search-input"
        />
        
        <div class="chats-list">
          <div 
            v-for="chat in filteredChats" 
            :key="chat.uuid"
            class="chat-item"
            @click="selectChat(chat)"
          >
            <div class="chat-avatar">
              <img 
                v-if="chat.image && chat.image !== 'null'"
                :src="`${API_URL}/media/${chat.image}`" 
                width="40" 
                height="40"
              />
              <div v-else class="default-avatar">
                {{ chat.type === 'p' ? '💬' : '👥' }}
              </div>
            </div>
            <div class="chat-info">
              <div class="chat-name">{{ chat.name }}</div>
              <div class="chat-type">
                {{ chat.type === 'p' ? 'Личный чат' : chat.type === 'g' ? 'Группа' : 'Канал' }}
              </div>
            </div>
          </div>
          
          <div v-if="filteredChats.length === 0" class="empty">
            Нет чатов для пересылки
          </div>
        </div>
      </div>
      
      <div class="modal-footer">
        <button @click="close" class="cancel-btn">Отмена</button>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, computed } from 'vue'
import { API_URL } from '../conf'

const props = defineProps({
  visible: {
    type: Boolean,
    default: false
  },
  chats: {
    type: Array,
    required: true
  },
  currentChatUuid: {
    type: String,
    required: true
  }
})

const emit = defineEmits(['close', 'select'])

const searchQuery = ref('')

const filteredChats = computed(() => {
  let result = props.chats.filter(c => c.uuid !== props.currentChatUuid)
  
  if (searchQuery.value) {
    const query = searchQuery.value.toLowerCase()
    result = result.filter(c => 
      c.name.toLowerCase().includes(query)
    )
  }
  
  return result
})

const close = () => {
  emit('close')
  searchQuery.value = ''
}

const selectChat = (chat) => {
  emit('select', chat)
  close()
}
</script>

<style scoped>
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

.modal {
  background: white;
  border-radius: 12px;
  width: 400px;
  max-width: 90%;
  max-height: 80vh;
  display: flex;
  flex-direction: column;
}

.modal-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 15px 20px;
  border-bottom: 1px solid #eee;
}

.modal-header h3 {
  margin: 0;
}

.close-btn {
  background: none;
  border: none;
  font-size: 20px;
  cursor: pointer;
  color: #999;
}

.close-btn:hover {
  color: #333;
}

.modal-body {
  flex: 1;
  overflow-y: auto;
  padding: 15px 20px;
}

.search-input {
  width: 100%;
  padding: 8px 12px;
  border: 1px solid #ddd;
  border-radius: 6px;
  margin-bottom: 15px;
  font-size: 14px;
}

.chats-list {
  max-height: 400px;
  overflow-y: auto;
}

.chat-item {
  display: flex;
  align-items: center;
  gap: 12px;
  padding: 10px;
  cursor: pointer;
  border-radius: 8px;
  transition: background 0.2s;
}

.chat-item:hover {
  background: #f5f5f5;
}

.chat-avatar img, .default-avatar {
  width: 40px;
  height: 40px;
  border-radius: 50%;
  object-fit: cover;
  background: #e0e0e0;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 20px;
}

.chat-info {
  flex: 1;
}

.chat-name {
  font-weight: bold;
  margin-bottom: 4px;
}

.chat-type {
  font-size: 12px;
  color: #666;
}

.empty {
  text-align: center;
  padding: 40px;
  color: #999;
}

.modal-footer {
  padding: 15px 20px;
  border-top: 1px solid #eee;
  display: flex;
  justify-content: flex-end;
}

.cancel-btn {
  padding: 8px 16px;
  background: #f0f0f0;
  border: none;
  border-radius: 6px;
  cursor: pointer;
}

.cancel-btn:hover {
  background: #e0e0e0;
}
</style>