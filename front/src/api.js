import { API_URL, DEBUG } from './conf'

const api = async (endpoint, options = {}) => {
  const token = localStorage.getItem('token')
  
  const headers = {
    'Content-Type': 'application/json',
    ...options.headers
  }
  
  if (token) {
    headers['Authorization'] = `Bearer ${token}`
  }
  
  const response = await fetch(`${API_URL}/api${endpoint}`, {
    ...options,
    headers
  })
  
  const data = await response.json()
  
  const newToken = response.headers.get('new_token')
  if (newToken) {
    localStorage.setItem('token', newToken)
  }
  
  const userLogin = response.headers.get('login')
  
  if (data.status === 'not a') {
    localStorage.removeItem('token')
    window.location.href = '/authorisation'
    throw new Error('Токен недействительный')
  }

    localStorage.setItem('login', userLogin)

  return { response, data, userLogin }
}

export default api