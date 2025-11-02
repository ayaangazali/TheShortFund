import type { Signal } from '../lib/api'
import { formatDistanceToNow } from 'date-fns'

interface SignalCardsProps {
  signals: Signal[]
}

export default function SignalCards({ signals }: SignalCardsProps) {
  if (signals.length === 0) {
    return (
      <div className="bg-white dark:bg-slate-800 rounded-2xl p-8 text-center shadow-lg">
        <p className="text-gray-500 dark:text-gray-400">No signals yet. Click Start to begin.</p>
      </div>
    )
  }

  return (
    <div className="space-y-4">
      {signals.map((signal, index) => (
        <div
          key={`${signal.timestamp}-${index}`}
          className="bg-white dark:bg-slate-800 rounded-2xl p-6 shadow-lg border-l-4 border-l-primary-500"
        >
          <div className="flex items-start justify-between mb-4">
            <div>
              <div className="flex items-center space-x-3">
                <span className="text-xs font-medium px-2 py-1 rounded bg-primary-100 dark:bg-primary-900 text-primary-700 dark:text-primary-300">
                  {signal.agent}
                </span>
                <span
                  className={`text-xs font-medium px-2 py-1 rounded ${
                    signal.side === 'long'
                      ? 'bg-green-100 dark:bg-green-900 text-green-700 dark:text-green-300'
                      : signal.side === 'short'
                      ? 'bg-red-100 dark:bg-red-900 text-red-700 dark:text-red-300'
                      : 'bg-gray-100 dark:bg-gray-700 text-gray-700 dark:text-gray-300'
                  }`}
                >
                  {signal.side.toUpperCase()}
                </span>
              </div>
              <h3 className="text-lg font-bold text-gray-900 dark:text-white mt-2">
                {signal.symbol}
              </h3>
            </div>
            <div className="text-right">
              <div className="text-xs text-gray-500 dark:text-gray-400">
                {formatDistanceToNow(new Date(signal.timestamp), { addSuffix: true })}
              </div>
              {signal.confidence && (
                <div className="text-sm font-medium text-gray-700 dark:text-gray-300 mt-1">
                  {(signal.confidence * 100).toFixed(0)}% confidence
                </div>
              )}
            </div>
          </div>

          {signal.side !== 'none' && (
            <div className="grid grid-cols-3 gap-4 mb-4">
              <div>
                <div className="text-xs text-gray-500 dark:text-gray-400">Entry</div>
                <div className="text-lg font-semibold text-gray-900 dark:text-white">
                  ${signal.entry?.toFixed(2)}
                </div>
              </div>
              <div>
                <div className="text-xs text-gray-500 dark:text-gray-400">Stop Loss</div>
                <div className="text-lg font-semibold text-red-600 dark:text-red-400">
                  ${signal.stop_loss?.toFixed(2)}
                </div>
              </div>
              <div>
                <div className="text-xs text-gray-500 dark:text-gray-400">Take Profit</div>
                <div className="text-lg font-semibold text-green-600 dark:text-green-400">
                  ${signal.take_profit?.toFixed(2)}
                </div>
              </div>
            </div>
          )}

          {signal.explain && (
            <div className="bg-gray-50 dark:bg-slate-700/50 rounded-lg p-4">
              <div className="text-sm text-gray-700 dark:text-gray-300 leading-relaxed">
                {signal.explain}
              </div>
            </div>
          )}
        </div>
      ))}
    </div>
  )
}
