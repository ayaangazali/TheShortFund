import { useState, useEffect } from 'react'
import type { EarningsEvent } from '../lib/api'
import { api } from '../lib/api'
import { format, parseISO } from 'date-fns'

interface EventCalendarProps {
  onEventClick?: (event: EarningsEvent) => void
}

export default function EventCalendar({ onEventClick }: EventCalendarProps) {
  const [events, setEvents] = useState<EarningsEvent[]>([])
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    fetchEvents()
  }, [])

  const fetchEvents = async () => {
    try {
      const data = await api.getEarnings()
      setEvents(data)
    } catch (error) {
      console.error('Error fetching earnings:', error)
    } finally {
      setLoading(false)
    }
  }

  if (loading) {
    return (
      <div className="bg-white dark:bg-slate-800 rounded-2xl p-6 shadow-lg">
        <div className="animate-pulse space-y-4">
          {[1, 2, 3].map((i) => (
            <div key={i} className="h-16 bg-gray-200 dark:bg-gray-700 rounded"></div>
          ))}
        </div>
      </div>
    )
  }

  return (
    <div className="bg-white dark:bg-slate-800 rounded-2xl p-6 shadow-lg">
      <h2 className="text-xl font-bold text-gray-900 dark:text-white mb-4">
        Upcoming Earnings
      </h2>

      {events.length === 0 ? (
        <p className="text-gray-500 dark:text-gray-400 text-center py-8">
          No upcoming earnings events
        </p>
      ) : (
        <div className="space-y-3">
          {events.slice(0, 10).map((event: EarningsEvent, index: number) => (
            <div
              key={`${event.symbol}-${event.date}-${index}`}
              onClick={() => onEventClick?.(event)}
              className="flex items-center justify-between p-4 bg-gray-50 dark:bg-slate-700/50 rounded-lg hover:bg-gray-100 dark:hover:bg-slate-700 cursor-pointer transition-colors"
            >
              <div className="flex items-center space-x-4">
                <div className="w-16 text-center">
                  <div className="text-xs text-gray-500 dark:text-gray-400">
                    {format(parseISO(event.date), 'MMM')}
                  </div>
                  <div className="text-2xl font-bold text-gray-900 dark:text-white">
                    {format(parseISO(event.date), 'd')}
                  </div>
                </div>
                <div>
                  <div className="font-semibold text-gray-900 dark:text-white">
                    {event.symbol}
                  </div>
                  {event.estimate && (
                    <div className="text-sm text-gray-500 dark:text-gray-400">
                      Est: ${event.estimate.toFixed(2)}
                    </div>
                  )}
                </div>
              </div>
              
              {event.surprise_pct !== undefined && (
                <div
                  className={`text-sm font-medium ${
                    event.surprise_pct >= 0
                      ? 'text-green-600 dark:text-green-400'
                      : 'text-red-600 dark:text-red-400'
                  }`}
                >
                  {event.surprise_pct >= 0 ? '+' : ''}{event.surprise_pct.toFixed(1)}%
                </div>
              )}
            </div>
          ))}
        </div>
      )}
    </div>
  )
}
