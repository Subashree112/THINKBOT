import { Route, Routes } from "react-router-dom";
import ProtectedRoute from "./components/ProtectedRoute";
import AppLayout from "./layouts/AppLayout";
import PublicLayout from "./layouts/PublicLayout";
import { AptitudeHome, TopicPage } from "./pages/Aptitude";
import { LoginPage, RegisterPage } from "./pages/AuthPages";
import Dashboard from "./pages/Dashboard";
import { DebugExercisePage, DebugHome } from "./pages/Debugging";
import Landing from "./pages/Landing";
import { MockHome, MockResultPage, MockTake } from "./pages/MockTests";
import NotFound from "./pages/NotFound";
import { LanguagePage, LessonPage, ProgrammingHome } from "./pages/Programming";
import ProgressPage from "./pages/ProgressPage";
import TutorPage from "./pages/Tutor";

export default function App() {
  return (
    <Routes>
      <Route element={<PublicLayout />}>
        <Route path="/" element={<Landing />} />
      </Route>
      <Route path="/login" element={<LoginPage />} />
      <Route path="/register" element={<RegisterPage />} />

      <Route path="/app" element={<ProtectedRoute />}>
        <Route element={<AppLayout />}>
          <Route index element={<Dashboard />} />
          <Route path="aptitude" element={<AptitudeHome />} />
          <Route path="aptitude/:category/:topic" element={<TopicPage />} />
          <Route path="programming" element={<ProgrammingHome />} />
          <Route path="programming/:language" element={<LanguagePage />} />
          <Route path="programming/:language/:slug" element={<LessonPage />} />
          <Route path="debugging" element={<DebugHome />} />
          <Route path="debugging/:id" element={<DebugExercisePage />} />
          <Route path="tutor" element={<TutorPage />} />
          <Route path="mock-tests" element={<MockHome />} />
          <Route path="mock-tests/:id/take" element={<MockTake />} />
          <Route path="mock-tests/:id/result" element={<MockResultPage />} />
          <Route path="progress" element={<ProgressPage />} />
          <Route path="*" element={<NotFound />} />
        </Route>
      </Route>
      <Route path="*" element={<NotFound />} />
    </Routes>
  );
}
