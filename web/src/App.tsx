import { BrowserRouter, Routes, Route } from 'react-router-dom'
import Layout from '@/components/Layout'
import Dashboard from '@/pages/Dashboard'
import Tasks from '@/pages/Tasks'
import TaskEditor from '@/pages/TaskEditor'
import Executions from '@/pages/Executions'
import ExecutionDetail from '@/pages/ExecutionDetail'

function App() {
  return (
    <BrowserRouter>
      <Layout>
        <Routes>
          <Route path="/" element={<Dashboard />} />
          <Route path="/tasks" element={<Tasks />} />
          <Route path="/tasks/new" element={<TaskEditor />} />
          <Route path="/tasks/:id" element={<TaskEditor />} />
          <Route path="/executions" element={<Executions />} />
          <Route path="/executions/:id" element={<ExecutionDetail />} />
        </Routes>
      </Layout>
    </BrowserRouter>
  )
}

export default App
