interface StatProps {
  label: string
  value: string | number
  change?: number
  suffix?: string
  className?: string
}

export default function Stat({ label, value, change, suffix, className = '' }: StatProps) {
  const isPositive = change !== undefined && change >= 0

  return (
    <div className={`${className}`}>
      <div className="text-sm font-medium text-gray-600 dark:text-gray-400 mb-2">
        {label}
      </div>
      <div className="flex flex-col space-y-1">
        <div className="text-3xl font-bold text-gray-900 dark:text-white">
          {value}
          {suffix && <span className="text-xl text-gray-500 dark:text-gray-400 ml-1">{suffix}</span>}
        </div>
        {change !== undefined && (
          <div
            className={`text-sm font-semibold ${
              isPositive ? 'text-green-600 dark:text-green-400' : 'text-red-600 dark:text-red-400'
            }`}
          >
            {isPositive ? '↑ +' : '↓ '}{Math.abs(change).toFixed(2)}%
          </div>
        )}
      </div>
    </div>
  )
}
