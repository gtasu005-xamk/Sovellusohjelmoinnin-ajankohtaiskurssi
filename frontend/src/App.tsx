import {Routes, Route} from "react-router-dom";
import DashboardPage from "./pages/DashboardPage.tsx";
import './App.css'
import RegisterPage from "./pages/RegisterPage.tsx";
import LoginPage from "./pages/LoginPage.tsx";
import ProtectedRoute from "./auth/ProtectedRoute.tsx";
import SessionsPage from "./pages/SessionsPage.tsx";
import SessionFormPage from "./pages/SessionFormPage.tsx";
import PlansPage from "./pages/PlansPage.tsx";
import PlanDetailPage from "./pages/PlanDetailPage.tsx";
import CalendarPage from "./pages/CalendarPage.tsx";
import GoalsPage from "./pages/GoalsPage.tsx";
import ProgressPage from "./pages/ProgressPage.tsx";
import InsightsPage from "./pages/InsightsPage.tsx";
import SettingsPage from "./pages/SettingsPage.tsx";

function App() {
  
  return (
    <Routes>
      <Route element={<ProtectedRoute />}>
              <Route path="/" element={<DashboardPage />} />
              <Route path="/sessions" element={<SessionsPage />} />
              <Route path="/sessions/new" element={<SessionFormPage />} />
              <Route path="/sessions/:sessionId" element={<SessionFormPage />} />
              <Route path="/plans" element={<PlansPage />} />
              <Route path="/plans/:planId" element={<PlanDetailPage />} />
              <Route path="/calendar" element={<CalendarPage />} />
              <Route path="/goals" element={<GoalsPage />} />
              <Route path="/progress" element={<ProgressPage />} />
              <Route path="/insights" element={<InsightsPage />} />
              <Route path="/settings" element={<SettingsPage />} />

      </Route>
      
      <Route path="/register" element={<RegisterPage />} />
      <Route path="/login" element={<LoginPage />} />
    </Routes>
  )

}

export default App
