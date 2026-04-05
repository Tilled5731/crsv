import { useWebSocketStore } from '../stores/ws'

export const useWebSocket = () => {
  const wsStore = useWebSocketStore()
  
  const ensureConnection = () => {
    const token = localStorage.getItem('token')
    
    if (token && !wsStore.isConnected) {
      wsStore.connect(token)
    }
  }
  
  return {
    wsStore,
    ensureConnection
  }
}