import { useEffect, useState, useCallback } from 'react'
import {
  PieChart,
  Pie,
  Cell,
  Legend,
  Tooltip,
  ResponsiveContainer,
  BarChart,
  Bar,
  XAxis,
  YAxis,
  CartesianGrid,
} from 'recharts'
import { getDashboard, getStats, connectWebSocket, disconnectWebSocket } from '../services/api'
import '../styles/Dashboard.css'

export default function Dashboard() {
  const [sentiments, setSentiments] = useState([])
  const [stats, setStats] = useState(null)
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState(null)
  const [wsConnected, setWsConnected] = useState(false)
  const [liveUpdates, setLiveUpdates] = useState([])

  const fetchData = useCallback(async () => {
    try {
      setLoading(true)
      const [dashRes, statsRes] = await Promise.all([getDashboard(), getStats()])

      setSentiments(dashRes.data.sentiments || [])
      setStats(statsRes.data || {})
      setError(null)
    } catch (err) {
      setError(err.message || 'Failed to load dashboard data')
      console.error('Dashboard error:', err)
    } finally {
      setLoading(false)
    }
  }, [])

  const handleWebSocketMessage = useCallback(
    (data) => {
      console.log('Real-time update:', data)

      // Update sentiments if it's a sentiment update
      if (data.type === 'new_sentiment') {
        setSentiments((prev) => {
          const exists = prev.find((s) => s.name === data.sentiment)
          if (exists) {
            return prev.map((s) =>
              s.name === data.sentiment ? { ...s, value: s.value + 1 } : s
            )
          } else {
            return [...prev, { name: data.sentiment, value: 1 }]
          }
        })

        // Add to live updates
        setLiveUpdates((prev) => [
          {
            id: Date.now(),
            text: data.text.substring(0, 50) + '...',
            sentiment: data.sentiment,
            timestamp: new Date().toLocaleTimeString(),
          },
          ...prev.slice(0, 9), // Keep last 10
        ])
      }

      // Update stats if provided
      if (data.type === 'stats_update') {
        setStats(data.stats)
      }
    },
    []
  )

  useEffect(() => {
    // Initial data fetch
    fetchData()

    // Connect to WebSocket for real-time updates
    const connectWS = async () => {
      try {
        await connectWebSocket(
          handleWebSocketMessage,
          (error) => {
            console.error('WebSocket error:', error)
            setWsConnected(false)
          },
          () => {
            setWsConnected(true)
          }
        )
      } catch (err) {
        console.log('WebSocket connection failed, falling back to polling')
        // Fallback to polling
        const interval = setInterval(fetchData, 5000)
        return () => clearInterval(interval)
      }
    }

    connectWS()

    return () => {
      disconnectWebSocket()
    }
  }, [fetchData, handleWebSocketMessage])

  const COLORS = {
    positive: '#10b981',
    negative: '#ef4444',
    neutral: '#f59e0b',
  }

  const getSentimentIcon = (sentiment) => {
    switch (sentiment) {
      case 'positive':
        return '😊'
      case 'negative':
        return '😞'
      case 'neutral':
        return '😐'
      default:
        return '❓'
    }
  }

  const isEmpty = sentiments.length === 0

  if (loading && isEmpty) {
    return (
      <div className="dashboard-container">
        <div className="loading-state">
          <div className="spinner"></div>
          <p className="loading-text">📊 Loading sentiment analytics...</p>
        </div>
      </div>
    )
  }

  if (error && isEmpty) {
    return (
      <div className="dashboard-container">
        <div className="error-box">
          <p className="error-title">❌ Error</p>
          <p className="error-message">{error}</p>
          <button onClick={fetchData} className="retry-button">
            Retry
          </button>
        </div>
      </div>
    )
  }

  const totalCalls = sentiments.reduce((sum, item) => sum + item.value, 0)
  const positiveCount = sentiments.find((s) => s.name === 'positive')?.value || 0
  const negativeCount = sentiments.find((s) => s.name === 'negative')?.value || 0
  const neutralCount = sentiments.find((s) => s.name === 'neutral')?.value || 0

  return (
    <div className="dashboard-container">
      <div className="dashboard-header">
        <div className="header-content">
          <h1>📊 Real-time Sentiment Analytics</h1>
          <p>Live sentiment analysis dashboard</p>
        </div>
        <div className="connection-status">
          <span className={`status-indicator ${wsConnected ? 'connected' : 'disconnected'}`}></span>
          <span className="status-text">
            {wsConnected ? '🟢 Live' : '🔄 Polling'}
          </span>
        </div>
      </div>

      {isEmpty ? (
        <div className="empty-state">
          <p className="empty-icon">📭</p>
          <p className="empty-title">No Analysis Data Yet</p>
          <p className="empty-subtitle">Upload audio files to see sentiment analytics</p>
        </div>
      ) : (
        <>
          {/* Key Metrics */}
          <div className="metrics-grid">
            <div className="metric-card total">
              <div className="metric-value">{totalCalls}</div>
              <div className="metric-label">Total Calls</div>
            </div>
            <div className="metric-card positive">
              <div className="metric-value">{positiveCount}</div>
              <div className="metric-label">Positive</div>
              <div className="metric-percentage">
                {totalCalls > 0 ? ((positiveCount / totalCalls) * 100).toFixed(1) : 0}%
              </div>
            </div>
            <div className="metric-card negative">
              <div className="metric-value">{negativeCount}</div>
              <div className="metric-label">Negative</div>
              <div className="metric-percentage">
                {totalCalls > 0 ? ((negativeCount / totalCalls) * 100).toFixed(1) : 0}%
              </div>
            </div>
            <div className="metric-card neutral">
              <div className="metric-value">{neutralCount}</div>
              <div className="metric-label">Neutral</div>
              <div className="metric-percentage">
                {totalCalls > 0 ? ((neutralCount / totalCalls) * 100).toFixed(1) : 0}%
              </div>
            </div>
          </div>

          {/* Charts Section */}
          <div className="charts-section">
            {/* Pie Chart */}
            <div className="chart-container">
              <h2>Sentiment Distribution</h2>
              {sentiments.length > 0 ? (
                <ResponsiveContainer width="100%" height={350}>
                  <PieChart>
                    <Pie
                      data={sentiments}
                      cx="50%"
                      cy="50%"
                      labelLine={false}
                      label={({ name, value }) => `${name}: ${value}`}
                      outerRadius={100}
                      fill="#8884d8"
                      dataKey="value"
                      animationBegin={0}
                      animationDuration={400}
                    >
                      {sentiments.map((entry, index) => (
                        <Cell key={`cell-${index}`} fill={COLORS[entry.name] || '#888'} />
                      ))}
                    </Pie>
                    <Tooltip formatter={(value) => `${value} calls`} />
                    <Legend />
                  </PieChart>
                </ResponsiveContainer>
              ) : null}
            </div>

            {/* Bar Chart */}
            <div className="chart-container">
              <h2>Sentiment Count</h2>
              {sentiments.length > 0 ? (
                <ResponsiveContainer width="100%" height={350}>
                  <BarChart data={sentiments}>
                    <CartesianGrid strokeDasharray="3 3" />
                    <XAxis dataKey="name" />
                    <YAxis />
                    <Tooltip />
                    <Bar dataKey="value" fill="#8884d8" radius={[8, 8, 0, 0]}>
                      {sentiments.map((entry, index) => (
                        <Cell key={`cell-${index}`} fill={COLORS[entry.name] || '#888'} />
                      ))}
                    </Bar>
                  </BarChart>
                </ResponsiveContainer>
              ) : null}
            </div>
          </div>

          {/* Live Updates Feed */}
          {liveUpdates.length > 0 && (
            <div className="live-feed-section">
              <h2>🔴 Live Updates</h2>
              <div className="live-feed">
                {liveUpdates.map((update) => (
                  <div key={update.id} className="live-item">
                    <div className="live-icon">
                      {getSentimentIcon(update.sentiment)}
                    </div>
                    <div className="live-content">
                      <p className="live-text">{update.text}</p>
                      <p className="live-time">{update.timestamp}</p>
                    </div>
                    <span
                      className="live-sentiment"
                      style={{ color: COLORS[update.sentiment] }}
                    >
                      {update.sentiment}
                    </span>
                  </div>
                ))}
              </div>
            </div>
          )}

          {/* Stats Card */}
          {stats && (
            <div className="stats-card">
              <h2>📈 Statistics</h2>
              <div className="stats-grid">
                <div className="stat-item">
                  <p className="stat-label">Avg Confidence</p>
                  <p className="stat-value">
                    {stats.avg_confidence
                      ? (stats.avg_confidence * 100).toFixed(1)
                      : 'N/A'}
                    %
                  </p>
                </div>
                <div className="stat-item">
                  <p className="stat-label">Most Common</p>
                  <p className="stat-value">
                    {stats.most_common || 'N/A'}
                  </p>
                </div>
                <div className="stat-item">
                  <p className="stat-label">Analysis Rate</p>
                  <p className="stat-value">
                    {stats.analysis_rate || 'N/A'} calls/min
                  </p>
                </div>
              </div>
            </div>
          )}

          {/* Refresh Button */}
          <button onClick={fetchData} className="refresh-button">
            🔄 Refresh Data
          </button>
        </>
      )}
    </div>
  )
}
