import React from 'react'

interface ToggleProps {
  enabled: boolean
  onChange: (enabled: boolean) => void
  label?: string
}

export default function Toggle({ enabled, onChange, label }: ToggleProps) {
  return (
    <label className="flex items-center cursor-pointer">
      {label && (
        <span className="mr-3 text-sm font-medium text-gray-700 dark:text-gray-300">
          {label}
        </span>
      )}
      <div className="relative">
        <input
          type="checkbox"
          checked={enabled}
          onChange={(e: React.ChangeEvent<HTMLInputElement>) => onChange(e.target.checked)}
          className="sr-only"
        />
        <div
          className={`block w-14 h-8 rounded-full transition-colors ${
            enabled ? 'bg-primary-600' : 'bg-gray-300 dark:bg-gray-600'
          }`}
        ></div>
        <div
          className={`absolute left-1 top-1 bg-white w-6 h-6 rounded-full transition-transform ${
            enabled ? 'transform translate-x-6' : ''
          }`}
        ></div>
      </div>
    </label>
  )
}
