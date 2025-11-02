import { API_URL } from './ws'

export interface Signal {
  agent: string
  symbol: string
  side: 'long' | 'short' | 'none'
  entry?: number
  stop_loss?: number
  take_profit?: number
  confidence?: number
  explain?: string
  timestamp: string
}

export interface Position {
  id: number
  symbol: string
  side: 'long' | 'short'
  qty: number
  entry: number
  current_price: number
  stop_loss?: number
  take_profit?: number
  pnl: number
  pnl_pct: number
  bars_held: number
  opened_at: string
}

export interface PnLSummary {
  today: number
  week: number
  total_trades: number
  win_rate: number
  avg_r: number
  daily_r: number
}

export interface EarningsEvent {
  symbol: string
  date: string
  estimate?: number
  actual?: number
  surprise_pct?: number
}

export const api = {
  async getOHLC(symbol: string, tf: string = '1m', lookback: number = 400) {
    const response = await fetch(
      `${API_URL}/market/ohlc?symbol=${symbol}&tf=${tf}&lookback=${lookback}`
    )
    const data = await response.json()
    return data
  },

  async getPulseTradeSignal(symbol: string, tf: string = '1m'): Promise<Signal> {
    const response = await fetch(
      `${API_URL}/signals/pulsetrade?symbol=${symbol}&tf=${tf}`,
      { method: 'POST' }
    )
    const data = await response.json()
    return data.data
  },

  async getSwingSageSignal(symbol: string): Promise<Signal> {
    const response = await fetch(
      `${API_URL}/signals/swingsage?symbol=${symbol}`,
      { method: 'POST' }
    )
    const data = await response.json()
    return data.data
  },

  async scanSwingSage(universe: string[]) {
    const response = await fetch(`${API_URL}/signals/swingsage/scan`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ universe }),
    })
    const data = await response.json()
    return data.data.results
  },

  async getEventEdgeSignal(symbol: string): Promise<Signal> {
    const response = await fetch(
      `${API_URL}/signals/eventedge?symbol=${symbol}`,
      { method: 'POST' }
    )
    const data = await response.json()
    return data.data
  },

  async executePaperOrder(order: {
    symbol: string
    side: 'long' | 'short'
    qty: number
    entry: number
    stop_loss?: number
    take_profit?: number
    agent: string
  }) {
    const response = await fetch(`${API_URL}/orders/paper`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(order),
    })
    return await response.json()
  },

  async getPositions(): Promise<Position[]> {
    const response = await fetch(`${API_URL}/orders/positions`)
    const data = await response.json()
    return data.data.positions || []
  },

  async closePosition(symbol: string) {
    const response = await fetch(`${API_URL}/orders/positions/${symbol}`, {
      method: 'DELETE',
    })
    return await response.json()
  },

  async getPnLToday(): Promise<PnLSummary> {
    const response = await fetch(`${API_URL}/orders/pnl/today`)
    const data = await response.json()
    return data.data
  },

  async activateKillSwitch() {
    const response = await fetch(`${API_URL}/orders/kill-switch`, {
      method: 'POST',
    })
    return await response.json()
  },

  async getEarnings(fromDate?: string, toDate?: string, symbol?: string): Promise<EarningsEvent[]> {
    let url = `${API_URL}/events/earnings?`
    if (fromDate) url += `from_date=${fromDate}&`
    if (toDate) url += `to_date=${toDate}&`
    if (symbol) url += `symbol=${symbol}`
    
    const response = await fetch(url)
    const data = await response.json()
    return data.data.events || []
  },

  async checkEarningsEvent(symbol: string, eventDate: string) {
    const response = await fetch(
      `${API_URL}/events/earnings/check?symbol=${symbol}&event_date=${eventDate}`,
      { method: 'POST' }
    )
    const data = await response.json()
    return data.data
  },
}
