import { useState, useEffect } from 'react'
import type { Position, PnLSummary } from '../lib/api'
import { api } from '../lib/api'

export default function PnLPanel() {
  const [pnl, setPnl] = useState<PnLSummary | null>(null)
  const [positions, setPositions] = useState<Position[]>([])
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    fetchData()
    const interval = setInterval(fetchData, 2000) // Update every 2 seconds
    return () => clearInterval(interval)
  }, [])

  const fetchData = async () => {
    try {
      const [pnlData, positionsData] = await Promise.all([
        api.getPnLToday(),
        api.getPositions(),
      ])
      setPnl(pnlData)
      setPositions(positionsData)
    } catch (error) {
      console.error('Error fetching P&L data:', error)
    } finally {
      setLoading(false)
    }
  }

  const handleClosePosition = async (symbol: string) => {
    if (!confirm(`Close position for ${symbol}?`)) return
    
    try {
      await api.closePosition(symbol)
      fetchData() // Refresh data
    } catch (error) {
      console.error('Error closing position:', error)
      alert('Failed to close position')
    }
  }

  const handleKillSwitch = async () => {
    if (!confirm('CLOSE ALL POSITIONS? This cannot be undone.')) return
    
    try {
      await api.activateKillSwitch()
      fetchData() // Refresh data
      alert('All positions closed')
    } catch (error) {
      console.error('Error activating kill switch:', error)
      alert('Failed to close positions')
    }
  }

  if (loading) {
    return (
      <div className="bg-white dark:bg-slate-800 rounded-xl p-6 shadow-lg">
        <div className="animate-pulse space-y-4">
          <div className="h-6 bg-gray-200 dark:bg-gray-700 rounded w-1/3"></div>
          <div className="grid grid-cols-4 gap-4">
            {[1, 2, 3, 4].map(i => (
              <div key={i} className="h-20 bg-gray-200 dark:bg-gray-700 rounded"></div>
            ))}
          </div>
        </div>
      </div>
    )
  }

  const unrealizedPnL = positions.reduce((sum, pos) => sum + pos.pnl, 0)

  return (
    <div className="space-y-4">
      {/* P&L Overview */}
      <div className="bg-slate-800/50 backdrop-blur-sm rounded-xl p-5 shadow-xl border border-slate-700/50">
        <div className="flex items-center justify-between mb-4">
          <h2 className="text-lg font-bold text-white">P&L Overview</h2>
          <button
            onClick={handleKillSwitch}
            className="px-3 py-1.5 bg-red-500/90 hover:bg-red-600 text-white rounded-lg text-xs font-semibold transition-all hover:scale-105 active:scale-95"
          >
            🛑 Kill Switch
          </button>
        </div>

        {pnl && (
          <div className="grid grid-cols-2 lg:grid-cols-4 gap-3">
            {/* Today's P&L */}
            <div className="bg-slate-700/40 backdrop-blur-sm rounded-lg p-3 border border-slate-600/30 hover:border-slate-500/50 transition-all">
              <div className="text-xs font-medium text-slate-400 mb-1.5 uppercase tracking-wide">
                Today's P&L
              </div>
              <div className={`text-xl font-bold mb-0.5 ${
                pnl.today >= 0 
                  ? 'text-green-400' 
                  : 'text-red-400'
              }`}>
                {pnl.today >= 0 ? '+' : ''}${pnl.today.toFixed(2)}
              </div>
              <div className={`text-xs font-medium ${
                pnl.today >= 0 ? 'text-green-400/80' : 'text-red-400/80'
              }`}>
                {pnl.today >= 0 ? '↗' : '↘'} {Math.abs((pnl.today / 100000) * 100).toFixed(3)}%
              </div>
            </div>

            {/* Week's P&L */}
            <div className="bg-slate-700/40 backdrop-blur-sm rounded-lg p-3 border border-slate-600/30 hover:border-slate-500/50 transition-all">
              <div className="text-xs font-medium text-slate-400 mb-1.5 uppercase tracking-wide">
                Week's P&L
              </div>
              <div className={`text-xl font-bold mb-0.5 ${
                pnl.week >= 0 
                  ? 'text-green-400' 
                  : 'text-red-400'
              }`}>
                {pnl.week >= 0 ? '+' : ''}${pnl.week.toFixed(2)}
              </div>
              <div className={`text-xs font-medium ${
                pnl.week >= 0 ? 'text-green-400/80' : 'text-red-400/80'
              }`}>
                {pnl.week >= 0 ? '↗' : '↘'} {Math.abs((pnl.week / 100000) * 100).toFixed(3)}%
              </div>
            </div>

            {/* Win Rate */}
            <div className="bg-slate-700/40 backdrop-blur-sm rounded-lg p-3 border border-slate-600/30 hover:border-slate-500/50 transition-all">
              <div className="text-xs font-medium text-slate-400 mb-1.5 uppercase tracking-wide">
                Win Rate
              </div>
              <div className="text-xl font-bold text-white mb-0.5">
                {pnl.win_rate.toFixed(1)}%
              </div>
              <div className="text-xs text-slate-400 font-medium">
                {pnl.total_trades} total trades
              </div>
            </div>

            {/* Avg R-Multiple */}
            <div className="bg-slate-700/40 backdrop-blur-sm rounded-lg p-3 border border-slate-600/30 hover:border-slate-500/50 transition-all">
              <div className="text-xs font-medium text-slate-400 mb-1.5 uppercase tracking-wide">
                Avg R-Multiple
              </div>
              <div className={`text-xl font-bold mb-0.5 ${
                pnl.avg_r >= 0 
                  ? 'text-green-400' 
                  : 'text-red-400'
              }`}>
                {pnl.avg_r >= 0 ? '+' : ''}{pnl.avg_r.toFixed(2)}R
              </div>
              <div className="text-xs text-slate-400 font-medium">
                Daily: {pnl.daily_r >= 0 ? '+' : ''}{pnl.daily_r.toFixed(2)}R
              </div>
            </div>
          </div>
        )}

        {/* Unrealized P&L */}
        {positions.length > 0 && (
          <div className="mt-4 pt-4 border-t border-slate-600/30">
            <div className="flex items-center justify-between bg-slate-700/30 rounded-lg p-3">
              <div className="text-xs font-medium text-slate-300 uppercase tracking-wide">
                Unrealized P&L <span className="text-slate-500">({positions.length} open)</span>
              </div>
              <div className={`text-lg font-bold ${
                unrealizedPnL >= 0 
                  ? 'text-green-400' 
                  : 'text-red-400'
              }`}>
                {unrealizedPnL >= 0 ? '+' : ''}${unrealizedPnL.toFixed(2)}
              </div>
            </div>
          </div>
        )}
      </div>

      {/* Positions Table */}
      <div className="bg-slate-800/50 backdrop-blur-sm rounded-xl p-5 shadow-xl border border-slate-700/50">
        <h2 className="text-lg font-bold text-white mb-4">
          Open Positions <span className="text-slate-400 text-sm">({positions.length})</span>
        </h2>

        {positions.length === 0 ? (
          <div className="text-center py-12">
            <div className="text-slate-600 mb-2">
              <svg className="w-16 h-16 mx-auto" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={1.5} d="M20 13V6a2 2 0 00-2-2H6a2 2 0 00-2 2v7m16 0v5a2 2 0 01-2 2H6a2 2 0 01-2-2v-5m16 0h-2.586a1 1 0 00-.707.293l-2.414 2.414a1 1 0 01-.707.293h-3.172a1 1 0 01-.707-.293l-2.414-2.414A1 1 0 006.586 13H4" />
              </svg>
            </div>
            <p className="text-slate-500">No open positions</p>
          </div>
        ) : (
          <div className="overflow-x-auto">
            <table className="w-full">
              <thead>
                <tr className="text-left text-xs font-semibold text-slate-400 uppercase tracking-wider border-b border-slate-700/50">
                  <th className="pb-3">Symbol</th>
                  <th className="pb-3">Side</th>
                  <th className="pb-3">Qty</th>
                  <th className="pb-3">Entry</th>
                  <th className="pb-3">Current</th>
                  <th className="pb-3">P&L</th>
                  <th className="pb-3">P&L %</th>
                  <th className="pb-3">Bars</th>
                  <th className="pb-3"></th>
                </tr>
              </thead>
              <tbody className="divide-y divide-slate-700/30">
                {positions.map((position) => (
                  <tr key={position.id} className="hover:bg-slate-700/20 transition-colors">
                    <td className="py-3 font-bold text-white">
                      {position.symbol}
                    </td>
                    <td className="py-3">
                      <span
                        className={`inline-block px-2 py-1 rounded text-xs font-bold uppercase ${
                          position.side === 'long'
                            ? 'bg-green-500/20 text-green-400 border border-green-500/30'
                            : 'bg-red-500/20 text-red-400 border border-red-500/30'
                        }`}
                      >
                        {position.side}
                      </span>
                    </td>
                    <td className="py-3 text-slate-300 text-sm">
                      {position.qty}
                    </td>
                    <td className="py-3 text-slate-300 text-sm">
                      ${position.entry.toFixed(2)}
                    </td>
                    <td className="py-3 text-slate-300 text-sm">
                      ${position.current_price.toFixed(2)}
                    </td>
                    <td
                      className={`py-3 font-bold ${
                        position.pnl >= 0
                          ? 'text-green-400'
                          : 'text-red-400'
                      }`}
                    >
                      {position.pnl >= 0 ? '+' : ''}${position.pnl.toFixed(2)}
                    </td>
                    <td
                      className={`py-3 font-semibold text-sm ${
                        position.pnl_pct >= 0
                          ? 'text-green-400'
                          : 'text-red-400'
                      }`}
                    >
                      {position.pnl_pct >= 0 ? '+' : ''}{position.pnl_pct.toFixed(2)}%
                    </td>
                    <td className="py-3 text-slate-400 text-sm">
                      {position.bars_held}
                    </td>
                    <td className="py-3">
                      <button
                        onClick={() => handleClosePosition(position.symbol)}
                        className="px-3 py-1 bg-slate-700 hover:bg-slate-600 text-white text-xs rounded-lg font-semibold transition-all hover:scale-105 active:scale-95 border border-slate-600/50"
                      >
                        Close
                      </button>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}
      </div>
    </div>
  )
}
