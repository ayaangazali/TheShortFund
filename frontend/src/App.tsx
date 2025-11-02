import { BrowserRouter, Routes, Route } from 'react-router-dom'
import { useState, useEffect } from 'react'
import Dashboard from './pages/Dashboard.tsx'
import SwingScan from './pages/SwingScan.tsx'
import Events from './pages/Events.tsx'

function App() {
  const [theme, setTheme] = useState<'light' | 'dark'>('dark')

  useEffect(() => {
    // Load theme from localStorage
    const savedTheme = localStorage.getItem('theme') as 'light' | 'dark' | null
    if (savedTheme) {
      setTheme(savedTheme)
    } else if (window.matchMedia('(prefers-color-scheme: dark)').matches) {
      setTheme('dark')
    }
  }, [])

  useEffect(() => {
    // Apply theme to document
    if (theme === 'dark') {
      document.documentElement.classList.add('dark')
    } else {
      document.documentElement.classList.remove('dark')
    }
    localStorage.setItem('theme', theme)
  }, [theme])

  const toggleTheme = () => {
    setTheme((prev: 'light' | 'dark') => prev === 'dark' ? 'light' : 'dark')
  }

  return (
    <BrowserRouter>
      <div className="min-h-screen bg-gray-50 dark:bg-slate-900 transition-colors">
        <Routes>
          <Route path="/" element={<Dashboard theme={theme} toggleTheme={toggleTheme} />} />
          <Route path="/swing" element={<SwingScan theme={theme} toggleTheme={toggleTheme} />} />
          <Route path="/events" element={<Events theme={theme} toggleTheme={toggleTheme} />} />
        </Routes>
      </div>
    </BrowserRouter>
  )
}

export default App
