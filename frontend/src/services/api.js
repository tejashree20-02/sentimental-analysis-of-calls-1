import axios from 'axios'

const API_BASE_URL = import.meta.env.VITE_API_URL || 'http://localhost:8000'
const WS_BASE_URL = import.meta.env.VITE_WS_URL || 'ws://localhost:8000'

// REST API Client
const api = axios.create({
  baseURL: API_BASE_URL,
  timeout: 60000, // 60 seconds for longer audio processing
})

// ============================================
// REST API Methods
// ============================================

export const uploadAudio = async (formData, onProgress) => {
  try {
    const response = await api.post('/upload', formData, {
      onUploadProgress: (progressEvent) => {
        const percentCompleted = Math.round(
          (progressEvent.loaded * 100) / progressEvent.total
        )
        if (onProgress) {
          onProgress(percentCompleted)
        }
      },
    })
    return response
  } catch (error) {
    console.error('Upload error:', error)
    throw new Error(error.response?.data?.detail || error.message || 'Upload failed')
  }
}

export const predictText = async (text) => {
  try {
    const response = await api.post('/predict', { text })
    return response
  } catch (error) {
    console.error('Prediction error:', error)
    throw new Error(error.response?.data?.detail || error.message || 'Prediction failed')
  }
}

export const getDashboard = async () => {
  try {
    const response = await api.get('/dashboard')
    return response
  } catch (error) {
    console.error('Dashboard error:', error)
    throw new Error(error.response?.data?.detail || error.message || 'Failed to load dashboard')
  }
}

export const getStats = async () => {
  try {
    const response = await api.get('/stats')
    return response
  } catch (error) {
    console.error('Stats error:', error)
    throw new Error(error.response?.data?.detail || error.message || 'Failed to load stats')
  }
}

// ============================================
// WebSocket for Real-time Updates
// ============================================

let ws = null

export const connectWebSocket = (onMessage, onError, onConnect) => {
  return new Promise((resolve, reject) => {
    try {
      ws = new WebSocket(`${WS_BASE_URL}/ws`)

      ws.onopen = () => {
        console.log('WebSocket connected')
        if (onConnect) onConnect()
        resolve(ws)
      }

      ws.onmessage = (event) => {
        try {
          const data = JSON.parse(event.data)
          console.log('WebSocket message:', data)
          if (onMessage) onMessage(data)
        } catch (err) {
          console.error('Error parsing WebSocket message:', err)
        }
      }

      ws.onerror = (error) => {
        console.error('WebSocket error:', error)
        if (onError) onError(error)
        reject(error)
      }

      ws.onclose = () => {
        console.log('WebSocket disconnected')
        ws = null
      }
    } catch (error) {
      console.error('WebSocket connection error:', error)
      if (onError) onError(error)
      reject(error)
    }
  })
}

export const disconnectWebSocket = () => {
  if (ws) {
    ws.close()
    ws = null
  }
}

export const sendWebSocketMessage = (message) => {
  if (ws && ws.readyState === WebSocket.OPEN) {
    ws.send(JSON.stringify(message))
  }
}

export const isWebSocketConnected = () => {
  return ws && ws.readyState === WebSocket.OPEN
}

export default api
