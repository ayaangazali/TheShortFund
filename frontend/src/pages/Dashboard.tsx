import { useState, useEffect } from 'react'
import { CandlestickData, Time } from 'lightweight-charts'
import TopBar from '../components/TopBar'
import Chart from '../components/Chart'
import SignalCards from '../components/SignalCards'
import PnLPanel from '../components/PnLPanel.tsx'
import { MarketDataStream, Bar } from '../lib/ws'
import { api, Signal } from '../lib/api'

interface DashboardProps {
  theme: 'light' | 'dark'
  toggleTheme: () => void
}

export default function Dashboard({ theme, toggleTheme }: DashboardProps) {
  const [symbol, setSymbol] = useState('AAPL')
  const [isRunning, setIsRunning] = useState(false)
  const [chartData, setChartData] = useState<CandlestickData[]>([])
  const [signals, setSignals] = useState<Signal[]>([])
  const [stream, setStream] = useState<MarketDataStream | null>(null)

  useEffect(() => {
    // Load initial chart data
    loadChartData()
  }, [symbol])

  useEffect(() => {
    if (isRunning) {
      startStreaming()
      startSignalGeneration()
    } else {
      stopStreaming()
    }

    return () => {
      stopStreaming()
    }
  }, [isRunning, symbol])

  const loadChartData = async () => {
    try {
      const response = await api.getOHLC(symbol, '1m', 400)
      if (response.status === 'ok' && response.data?.bars) {
        const bars: CandlestickData[] = response.data.bars.map((bar: any) => ({
          time: new Date(bar.timestamp).getTime() / 1000,
          open: bar.open,
          high: bar.high,
          low: bar.low,
          close: bar.close,
        }))
        setChartData(bars)
      }
    } catch (error) {
      console.error('Error loading chart data:', error)
    }
  }

  const startStreaming = () => {
    const newStream = new MarketDataStream(
      symbol,
      (bar: Bar) => {
        // Add new bar to chart
        const newBar: CandlestickData = {
          time: (new Date(bar.timestamp).getTime() / 1000) as Time,
          open: bar.open,
          high: bar.high,
          low: bar.low,
          close: bar.close,
        }
        setChartData((prev: CandlestickData[]) => [...prev.slice(-399), newBar])
      },
      (error) => {
        console.error('WebSocket error:', error)
      }
    )
    newStream.connect()
    setStream(newStream)
  }

  const stopStreaming = () => {
    if (stream) {
      stream.disconnect()
      setStream(null)
    }
  }

  const startSignalGeneration = () => {
    // Generate signal every 10 seconds
    const interval = setInterval(async () => {
      try {
        const signal = await api.getPulseTradeSignal(symbol, '1m')
        setSignals((prev: Signal[]) => [signal, ...prev].slice(0, 10))
      } catch (error) {
        console.error('Error generating signal:', error)
      }
    }, 10000)

    // Store interval ID for cleanup
    ;(window as any).signalInterval = interval
  }

  const handleStart = () => {
    setIsRunning(true)
  }

  const handleStop = () => {
    setIsRunning(false)
    if ((window as any).signalInterval) {
      clearInterval((window as any).signalInterval)
    }
  }

  return (
    <div>
      <TopBar
        theme={theme}
        toggleTheme={toggleTheme}
        symbol={symbol}
        onSymbolChange={setSymbol}
        isRunning={isRunning}
        onStart={handleStart}
        onStop={handleStop}
      />

      <div className="max-w-7xl mx-auto px-6 py-8">
        <div className="grid grid-cols-1 lg:grid-cols-3 gap-8">
          {/* Left: Chart + Signals */}
          <div className="lg:col-span-2 space-y-8">
            <div>
              <h2 className="text-2xl font-bold text-gray-900 dark:text-white mb-4">
                {symbol} - Live Chart
              </h2>
              <Chart data={chartData} theme={theme} />
            </div>

            <div>
              <h2 className="text-2xl font-bold text-gray-900 dark:text-white mb-4">
                PulseTrade Signals
              </h2>
              <SignalCards signals={signals} />
            </div>
          </div>

          {/* Right: P&L Panel */}
          <div className="lg:col-span-1">
            <PnLPanel />
          </div>
        </div>
      </div>
    </div>
  )
}
