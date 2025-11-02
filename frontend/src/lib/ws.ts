const API_URL = import.meta.env.VITE_API_URL || 'http://localhost:8000'
const WS_URL = import.meta.env.VITE_WS_URL || 'ws://localhost:8000'

export interface Bar {
  timestamp: string
  symbol: string
  open: number
  high: number
  low: number
  close: number
  volume: number
}

export class MarketDataStream {
  private ws: WebSocket | null = null
  private symbol: string
  private onBar: (bar: Bar) => void
  private onError?: (error: Event) => void
  private reconnectAttempts = 0
  private maxReconnectAttempts = 5
  private reconnectDelay = 2000

  constructor(
    symbol: string,
    onBar: (bar: Bar) => void,
    onError?: (error: Event) => void
  ) {
    this.symbol = symbol
    this.onBar = onBar
    this.onError = onError
  }

  connect() {
    const url = `${WS_URL}/market/stream?symbol=${this.symbol}`
    this.ws = new WebSocket(url)

    this.ws.onopen = () => {
      console.log(`WebSocket connected for ${this.symbol}`)
      this.reconnectAttempts = 0
    }

    this.ws.onmessage = (event) => {
      try {
        const bar: Bar = JSON.parse(event.data)
        this.onBar(bar)
      } catch (error) {
        console.error('Error parsing WebSocket message:', error)
      }
    }

    this.ws.onerror = (error) => {
      console.error('WebSocket error:', error)
      if (this.onError) {
        this.onError(error)
      }
    }

    this.ws.onclose = () => {
      console.log('WebSocket closed')
      this.attemptReconnect()
    }
  }

  private attemptReconnect() {
    if (this.reconnectAttempts < this.maxReconnectAttempts) {
      this.reconnectAttempts++
      console.log(
        `Attempting to reconnect (${this.reconnectAttempts}/${this.maxReconnectAttempts})...`
      )
      setTimeout(() => this.connect(), this.reconnectDelay)
    } else {
      console.error('Max reconnection attempts reached')
    }
  }

  disconnect() {
    if (this.ws) {
      this.ws.close()
      this.ws = null
    }
  }

  isConnected(): boolean {
    return this.ws !== null && this.ws.readyState === WebSocket.OPEN
  }
}

export { API_URL }
