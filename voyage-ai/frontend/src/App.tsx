import { Routes, Route } from 'react-router-dom'
import MainLayout from './layouts/MainLayout'
import Dashboard from './pages/Dashboard'
import DataUpload from './pages/DataUpload'
import ModelTraining from './pages/ModelTraining'
import Segments from './pages/Segments'
import Analytics from './pages/Analytics'
import Insights from './pages/Insights'
import Metrics from './pages/Metrics'
import Predictions from './pages/Predictions'

function App() {
  return (
    <Routes>
      <Route path="/" element={<MainLayout />}>
        <Route index element={<Dashboard />} />
        <Route path="upload" element={<DataUpload />} />
        <Route path="training" element={<ModelTraining />} />
        <Route path="segments" element={<Segments />} />
        <Route path="analytics" element={<Analytics />} />
        <Route path="insights" element={<Insights />} />
        <Route path="metrics" element={<Metrics />} />
        <Route path="predictions" element={<Predictions />} />
      </Route>
    </Routes>
  )
}

export default App
