import { useState } from 'react'
import TopBar from '../components/TopBar'
import EventCalendar from '../components/EventCalendar'
import { api, EarningsEvent } from '../lib/api'

interface EventsProps {
  theme: 'light' | 'dark'
  toggleTheme: () => void
}

export default function Events({ theme, toggleTheme }: EventsProps) {
  const [selectedEvent, setSelectedEvent] = useState<EarningsEvent | null>(null)
  const [eventCheck, setEventCheck] = useState<any>(null)
  const [loading, setLoading] = useState(false)

  const handleEventClick = async (event: EarningsEvent) => {
    setSelectedEvent(event)
    setLoading(true)

    try {
      const check = await api.checkEarningsEvent(event.symbol, event.date)
      setEventCheck(check)
    } catch (error) {
      console.error('Error checking event:', error)
      setEventCheck({ error: 'Failed to check event' })
    } finally {
      setLoading(false)
    }
  }

  return (
    <div>
      <TopBar theme={theme} toggleTheme={toggleTheme} />

      <div className="max-w-7xl mx-auto px-6 py-8">
        <h1 className="text-3xl font-bold text-gray-900 dark:text-white mb-8">
          Earnings Calendar & EventEdge Analysis
        </h1>

        <div className="grid grid-cols-1 lg:grid-cols-3 gap-8">
          {/* Calendar */}
          <div className="lg:col-span-1">
            <EventCalendar onEventClick={handleEventClick} />
          </div>

          {/* Event Analysis */}
          <div className="lg:col-span-2">
            {!selectedEvent ? (
              <div className="bg-white dark:bg-slate-800 rounded-2xl p-12 shadow-lg text-center">
                <div className="text-gray-500 dark:text-gray-400">
                  <svg
                    className="mx-auto h-12 w-12 mb-4"
                    fill="none"
                    stroke="currentColor"
                    viewBox="0 0 24 24"
                  >
                    <path
                      strokeLinecap="round"
                      strokeLinejoin="round"
                      strokeWidth={2}
                      d="M8 7V3m8 4V3m-9 8h10M5 21h14a2 2 0 002-2V7a2 2 0 00-2-2H5a2 2 0 00-2 2v12a2 2 0 002 2z"
                    />
                  </svg>
                  <p>Select an earnings event to see EventEdge analysis</p>
                </div>
              </div>
            ) : (
              <div className="space-y-6">
                {/* Event Details */}
                <div className="bg-white dark:bg-slate-800 rounded-2xl p-6 shadow-lg">
                  <h2 className="text-2xl font-bold text-gray-900 dark:text-white mb-4">
                    {selectedEvent.symbol}
                  </h2>
                  <div className="grid grid-cols-2 gap-4 text-sm">
                    <div>
                      <div className="text-gray-500 dark:text-gray-400">Date</div>
                      <div className="text-gray-900 dark:text-white font-medium">
                        {selectedEvent.date}
                      </div>
                    </div>
                    {selectedEvent.estimate && (
                      <div>
                        <div className="text-gray-500 dark:text-gray-400">Estimate</div>
                        <div className="text-gray-900 dark:text-white font-medium">
                          ${selectedEvent.estimate.toFixed(2)}
                        </div>
                      </div>
                    )}
                    {selectedEvent.actual && (
                      <div>
                        <div className="text-gray-500 dark:text-gray-400">Actual</div>
                        <div className="text-gray-900 dark:text-white font-medium">
                          ${selectedEvent.actual.toFixed(2)}
                        </div>
                      </div>
                    )}
                    {selectedEvent.surprise_pct !== undefined && (
                      <div>
                        <div className="text-gray-500 dark:text-gray-400">Surprise</div>
                        <div
                          className={`font-medium ${
                            selectedEvent.surprise_pct >= 0
                              ? 'text-green-600 dark:text-green-400'
                              : 'text-red-600 dark:text-red-400'
                          }`}
                        >
                          {selectedEvent.surprise_pct >= 0 ? '+' : ''}
                          {selectedEvent.surprise_pct.toFixed(1)}%
                        </div>
                      </div>
                    )}
                  </div>
                </div>

                {/* EventEdge Analysis */}
                {loading ? (
                  <div className="bg-white dark:bg-slate-800 rounded-2xl p-8 shadow-lg">
                    <div className="animate-pulse space-y-4">
                      <div className="h-4 bg-gray-200 dark:bg-gray-700 rounded w-3/4"></div>
                      <div className="h-4 bg-gray-200 dark:bg-gray-700 rounded w-1/2"></div>
                    </div>
                  </div>
                ) : eventCheck ? (
                  <div className="bg-white dark:bg-slate-800 rounded-2xl p-6 shadow-lg">
                    <h3 className="text-xl font-bold text-gray-900 dark:text-white mb-4">
                      EventEdge Recommendation
                    </h3>

                    {eventCheck.error ? (
                      <div className="text-red-600 dark:text-red-400">{eventCheck.error}</div>
                    ) : (
                      <div className="space-y-4">
                        <div className="flex items-center space-x-3">
                          <span className="text-sm font-medium text-gray-600 dark:text-gray-400">
                            Recommendation:
                          </span>
                          <span
                            className={`px-3 py-1 rounded-lg text-sm font-medium ${
                              eventCheck.recommendation === 'buy'
                                ? 'bg-green-100 dark:bg-green-900 text-green-700 dark:text-green-300'
                                : eventCheck.recommendation === 'avoid'
                                ? 'bg-red-100 dark:bg-red-900 text-red-700 dark:text-red-300'
                                : eventCheck.recommendation === 'wait'
                                ? 'bg-yellow-100 dark:bg-yellow-900 text-yellow-700 dark:text-yellow-300'
                                : 'bg-gray-100 dark:bg-gray-700 text-gray-700 dark:text-gray-300'
                            }`}
                          >
                            {eventCheck.recommendation.toUpperCase()}
                          </span>
                        </div>

                        <div className="bg-gray-50 dark:bg-slate-700/50 rounded-lg p-4">
                          <div className="text-sm text-gray-700 dark:text-gray-300 leading-relaxed">
                            {eventCheck.reason}
                          </div>
                        </div>

                        {eventCheck.days_until !== undefined && (
                          <div className="text-sm text-gray-600 dark:text-gray-400">
                            Days until event: <span className="font-medium">{eventCheck.days_until}</span>
                          </div>
                        )}
                      </div>
                    )}
                  </div>
                ) : null}
              </div>
            )}
          </div>
        </div>
      </div>
    </div>
  )
}
