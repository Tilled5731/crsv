import { defineStore } from 'pinia'
import { ref } from 'vue'
import { API_URL } from '../conf'

export const useWebSocketStore = defineStore('websocket', () => {
  const ws = ref(null)
  const chatWs = ref(null)
  const isConnected = ref(false)
  const isChatConnected = ref(false)
  const onlineUsers = ref([])
  let pingInterval = null
  let messageCallback = null
  
  const connect = (token) => {
    if (ws.value?.readyState === WebSocket.OPEN || isConnected.value) {
      return
    }
    
    if (!token) return
    
    const wsUrl = `${API_URL.replace('http', 'ws')}/ws/online/?token=${token}`
    ws.value = new WebSocket(wsUrl)
    
    ws.value.onopen = () => {
      isConnected.value = true
    }
    
    ws.value.onmessage = (event) => {
      const data = JSON.parse(event.data)
      
      if (data.type === 'online_list') {
        onlineUsers.value = data.users
      }
      
      if (data.type === 'user_online') {
        if (!onlineUsers.value.includes(data.login)) {
          onlineUsers.value.push(data.login)
        }
      }
      
      if (data.type === 'user_offline') {
        onlineUsers.value = onlineUsers.value.filter(login => login !== data.login)
      }
    }
    
    ws.value.onclose = () => {
      isConnected.value = false
      onlineUsers.value = []
      ws.value = null
    }
    
    ws.value.onerror = (error) => {
      alert('WebSocket online ошибка:', error)
    }
  }
  
  const connectChats = (token, onMessage) => {
    if (chatWs.value?.readyState === WebSocket.OPEN || isChatConnected.value) {
      if (onMessage) {
        messageCallback = onMessage
      }
      return
    }
    
    if (!token) return
    
    messageCallback = onMessage
    
    const wsUrl = `${API_URL.replace('http', 'ws')}/ws/chats/?token=${token}`
    chatWs.value = new WebSocket(wsUrl)
    
    chatWs.value.onopen = () => {
      isChatConnected.value = true
      
      if (pingInterval) clearInterval(pingInterval)
      pingInterval = setInterval(() => {
        if (chatWs.value?.readyState === WebSocket.OPEN) {
          chatWs.value.send(JSON.stringify({ action: 'ping' }))
        }
      }, 30000)
    }
    
    chatWs.value.onmessage = (event) => {
      const data = JSON.parse(event.data)
      
      if (data.type === 'new_message' && messageCallback) {
        if (!data.chat_uuid && data.message && data.message.chat_uuid) {
          data.chat_uuid = data.message.chat_uuid
        }
        messageCallback(data)
      }
      else if (messageCallback) {
        messageCallback(data)
      }
    }
    
    chatWs.value.onclose = () => {
      isChatConnected.value = false
      chatWs.value = null
      if (pingInterval) {
        clearInterval(pingInterval)
        pingInterval = null
      }
    }
    
    chatWs.value.onerror = (error) => {
      alert('WebSocket chats ошибка:', error)
    }
  }
  
  const disconnectChats = () => {
    if (chatWs.value) {
      chatWs.value.close()
      chatWs.value = null
    }
    if (pingInterval) {
      clearInterval(pingInterval)
      pingInterval = null
    }
    isChatConnected.value = false
    messageCallback = null
  }
  
  const disconnect = () => {
    if (ws.value) {
      ws.value.close()
    }
    if (chatWs.value) {
      chatWs.value.close()
    }
    if (pingInterval) {
      clearInterval(pingInterval)
      pingInterval = null
    }
    messageCallback = null
  }
  
  return {
    ws,
    chatWs,
    isConnected,
    isChatConnected,
    onlineUsers,
    connect,
    connectChats,
    disconnectChats,
    disconnect
  }
})