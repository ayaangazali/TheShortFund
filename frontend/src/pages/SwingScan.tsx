import React, { useState } from 'react'
import TopBar from '../components/TopBar'
import { api } from '../lib/api'

interface DashboardProps {
  theme: 'light' | 'dark'
  toggleTheme: () => void
}

// Mock data for demonstration
const MOCK_RESULTS = [
  {
    symbol: 'AAPL',
    signal: {
      side: 'long',
      entry: 178.45,
      stop_loss: 175.20,
      take_profit: 185.80,
      confidence: 0.87,
      explain: 'Strong uptrend with bullish RSI divergence, breaking above 50-day MA with increasing volume'
    },
    sparkline: [175, 176, 174, 175.5, 177, 178, 178.5, 179, 178.45]
  },
  {
    symbol: 'NVDA',
    signal: {
      side: 'long',
      entry: 485.20,
      stop_loss: 478.50,
      take_profit: 498.60,
      confidence: 0.92,
      explain: 'Breakout above consolidation zone, golden cross on daily chart, AI sector momentum'
    },
    sparkline: [478, 480, 482, 481, 483, 485, 486, 485.5, 485.20]
  },
  {
    symbol: 'TSLA',
    signal: {
      side: 'short',
      entry: 242.80,
      stop_loss: 248.50,
      take_profit: 232.10,
      confidence: 0.78,
      explain: 'Bearish engulfing pattern at resistance, declining volume, overbought on RSI'
    },
    sparkline: [248, 247, 246, 245, 244, 243, 242.5, 243, 242.80]
  },
  {
    symbol: 'MSFT',
    signal: {
      side: 'long',
      entry: 385.60,
      stop_loss: 381.20,
      take_profit: 395.40,
      confidence: 0.84,
      explain: 'Cup and handle pattern forming, strong earnings momentum, institutional buying'
    },
    sparkline: [380, 382, 383, 384, 385, 385.5, 386, 385.8, 385.60]
  },
  {
    symbol: 'META',
    signal: {
      side: 'long',
      entry: 512.30,
      stop_loss: 506.80,
      take_profit: 524.90,
      confidence: 0.81,
      explain: 'Ascending triangle breakout, bullish MACD crossover, above key support levels'
    },
    sparkline: [505, 507, 509, 510, 511, 512, 513, 512.5, 512.30]
  },
  {
    symbol: 'GOOGL',
    signal: {
      side: 'neutral',
      entry: null,
      stop_loss: null,
      take_profit: null,
      confidence: 0.45,
      explain: 'Consolidating in tight range, awaiting catalyst, mixed technical signals'
    },
    sparkline: [138, 138.5, 138.2, 138.4, 138.3, 138.5, 138.4, 138.3, 138.40]
  },
  {
    symbol: 'AMD',
    signal: {
      side: 'long',
      entry: 128.75,
      stop_loss: 125.30,
      take_profit: 136.20,
      confidence: 0.79,
      explain: 'Higher lows pattern, bouncing off 200-day MA, sector rotation into semis'
    },
    sparkline: [125, 126, 127, 126.5, 127.5, 128, 129, 128.8, 128.75]
  },
  {
    symbol: 'SPY',
    signal: {
      side: 'long',
      entry: 452.80,
      stop_loss: 449.60,
      take_profit: 458.40,
      confidence: 0.75,
      explain: 'Holding above key moving averages, market breadth improving, bullish trend intact'
    },
    sparkline: [449, 450, 451, 450.5, 451.5, 452, 453, 452.5, 452.80]
  }
]

export default function SwingScan({ theme, toggleTheme }: DashboardProps) {
  const [universe, setUniverse] = useState('SPY,QQQ,AAPL,MSFT,GOOGL,NVDA,TSLA,META,AMZN')
  const [results, setResults] = useState<any[]>(MOCK_RESULTS)
  const [loading, setLoading] = useState(false)

  const handleScan = async () => {
    setLoading(true)
    try {
      const symbols = universe.split(',').map((s: string) => s.trim()).filter(Boolean)
      const scanResults = await api.scanSwingSage(symbols)
      setResults(scanResults)
    } catch (error) {
      console.error('Error scanning:', error)
      alert('Scan failed')
    } finally {
      setLoading(false)
    }
  }

  return (
    <div>
      <TopBar theme={theme} toggleTheme={toggleTheme} />

      <div className="max-w-7xl mx-auto px-6 py-8">
        <h1 className="text-3xl font-bold text-gray-900 dark:text-white mb-8">
          SwingSage Scanner
        </h1>

        {/* Input Section */}
        <div className="bg-white dark:bg-slate-800 rounded-2xl p-6 shadow-lg mb-8">
          <div className="space-y-4">
            <div>
              <label className="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-2">
                Symbols (comma-separated)
              </label>
              <input
                type="text"
                value={universe}
                onChange={(e: React.ChangeEvent<HTMLInputElement>) => setUniverse(e.target.value)}
                className="w-full px-4 py-2 border border-gray-300 dark:border-slate-600 rounded-lg bg-white dark:bg-slate-700 text-gray-900 dark:text-white focus:outline-none focus:ring-2 focus:ring-primary-500"
                placeholder="SPY,QQQ,AAPL,MSFT..."
              />
            </div>
            <button
              onClick={handleScan}
              disabled={loading}
              className="px-6 py-3 bg-primary-600 hover:bg-primary-700 disabled:bg-gray-400 text-white rounded-lg font-medium transition-colors"
            >
              {loading ? 'Scanning...' : 'Scan Universe'}
            </button>
          </div>
        </div>

        {/* Results Table */}
        {results.length > 0 && (
          <div className="bg-white dark:bg-slate-800 rounded-2xl p-6 shadow-lg">
            <h2 className="text-xl font-bold text-gray-900 dark:text-white mb-4">
              Scan Results ({results.length})
            </h2>

            <div className="overflow-x-auto">
              <table className="w-full">
                <thead>
                  <tr className="text-left text-xs font-medium text-gray-500 dark:text-gray-400 uppercase tracking-wider border-b border-gray-200 dark:border-slate-700">
                    <th className="pb-3">Symbol</th>
                    <th className="pb-3">Signal</th>
                    <th className="pb-3">Entry</th>
                    <th className="pb-3">Stop Loss</th>
                    <th className="pb-3">Take Profit</th>
                    <th className="pb-3">Confidence</th>
                    <th className="pb-3">Reason</th>
                    <th className="pb-3">Chart</th>
                  </tr>
                </thead>
                <tbody className="divide-y divide-gray-200 dark:divide-slate-700">
                  {results.map((result, index) => (
                    <tr key={index} className="text-sm">
                      <td className="py-3 font-medium text-gray-900 dark:text-white">
                        {result.symbol}
                      </td>
                      <td className="py-3">
                        <span
                          className={`px-2 py-1 rounded text-xs font-medium ${
                            result.signal.side === 'long'
                              ? 'bg-green-100 dark:bg-green-900 text-green-700 dark:text-green-300'
                              : result.signal.side === 'short'
                              ? 'bg-red-100 dark:bg-red-900 text-red-700 dark:text-red-300'
                              : 'bg-gray-100 dark:bg-gray-700 text-gray-700 dark:text-gray-300'
                          }`}
                        >
                          {result.signal.side}
                        </span>
                      </td>
                      <td className="py-3 text-gray-700 dark:text-gray-300">
                        {result.signal.entry ? `$${result.signal.entry.toFixed(2)}` : '-'}
                      </td>
                      <td className="py-3 text-gray-700 dark:text-gray-300">
                        {result.signal.stop_loss ? `$${result.signal.stop_loss.toFixed(2)}` : '-'}
                      </td>
                      <td className="py-3 text-gray-700 dark:text-gray-300">
                        {result.signal.take_profit ? `$${result.signal.take_profit.toFixed(2)}` : '-'}
                      </td>
                      <td className="py-3 text-gray-700 dark:text-gray-300">
                        {result.signal.confidence ? `${(result.signal.confidence * 100).toFixed(0)}%` : '-'}
                      </td>
                      <td className="py-3 text-gray-700 dark:text-gray-300 max-w-md truncate">
                        {result.signal.explain || '-'}
                      </td>
                      <td className="py-3">
                        {result.sparkline && result.sparkline.length > 0 && (
                          <MiniSparkline data={result.sparkline} theme={theme} />
                        )}
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          </div>
        )}
      </div>
    </div>
  )
}

// Mini sparkline component
function MiniSparkline({ data, theme }: { data: number[]; theme: 'light' | 'dark' }) {
  const width = 80
  const height = 30
  const min = Math.min(...data)
  const max = Math.max(...data)
  const range = max - min

  const points = data
    .map((value, index) => {
      const x = (index / (data.length - 1)) * width
      const y = height - ((value - min) / range) * height
      return `${x},${y}`
    })
    .join(' ')

  const isUp = data[data.length - 1] > data[0]

  return (
    <svg width={width} height={height} className="inline-block">
      <polyline
        points={points}
        fill="none"
        stroke={isUp ? (theme === 'dark' ? '#4ade80' : '#16a34a') : (theme === 'dark' ? '#f87171' : '#dc2626')}
        strokeWidth="2"
      />
    </svg>
  )
}
