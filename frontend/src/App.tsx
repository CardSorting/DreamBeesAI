import { Routes, Route } from 'react-router-dom'
import { motion } from 'framer-motion'
import { useEffect, useState } from 'react'
import Layout from './components/Layout'
import GeneratePage from './pages/GeneratePage'
import ModelsPage from './pages/ModelsPage'
import GalleryPage from './pages/GalleryPage'
import ImageDetailPage from './pages/ImageDetailPage'
import ApiDocsPage from './pages/ApiDocsPage'
import { sessionManager } from './services/session'

function App() {
  const [isInitialized, setIsInitialized] = useState(false)
  const [initError, setInitError] = useState<string | null>(null)

  useEffect(() => {
    const initializeApp = async () => {
      try {
        await sessionManager.initialize()
        setIsInitialized(true)
        console.log('✅ App initialized with session management')
      } catch (error) {
        console.error('❌ Failed to initialize app:', error)
        setInitError(error instanceof Error ? error.message : 'Failed to initialize app')
        setIsInitialized(true) // Still show the app even if session init fails
      }
    }

    initializeApp()
  }, [])

  if (!isInitialized) {
    return (
      <div className="min-h-screen bg-gray-50 flex items-center justify-center">
        <div className="text-center">
          <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-blue-600 mx-auto mb-4"></div>
          <p className="text-gray-600">Initializing DreamBeesArt...</p>
        </div>
      </div>
    )
  }

  if (initError) {
    console.warn('⚠️ App initialized with errors:', initError)
  }

  return (
    <motion.div
      initial={{ opacity: 0 }}
      animate={{ opacity: 1 }}
      transition={{ duration: 0.5 }}
      className="min-h-screen bg-gray-50"
    >
      <Layout>
        <Routes>
          <Route path="/" element={<GeneratePage />} />
          <Route path="/models" element={<ModelsPage />} />
          <Route path="/gallery" element={<GalleryPage />} />
          <Route path="/gallery/:filename" element={<ImageDetailPage />} />
          <Route path="/api-docs" element={<ApiDocsPage />} />
        </Routes>
      </Layout>
    </motion.div>
  )
}

export default App
