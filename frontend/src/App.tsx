import { Routes, Route } from 'react-router-dom'
import { motion } from 'framer-motion'
import Layout from './components/Layout'
import HomePage from './pages/HomePage'
import GeneratePage from './pages/GeneratePage'
import ModelsPage from './pages/ModelsPage'
import EnhancePage from './pages/EnhancePage'
import StatusPage from './pages/StatusPage'

function App() {
  return (
    <motion.div
      initial={{ opacity: 0 }}
      animate={{ opacity: 1 }}
      transition={{ duration: 0.5 }}
      className="min-h-screen bg-gray-50"
    >
      <Layout>
        <Routes>
          <Route path="/" element={<HomePage />} />
          <Route path="/generate" element={<GeneratePage />} />
          <Route path="/models" element={<ModelsPage />} />
          <Route path="/enhance" element={<EnhancePage />} />
          <Route path="/status" element={<StatusPage />} />
        </Routes>
      </Layout>
    </motion.div>
  )
}

export default App
