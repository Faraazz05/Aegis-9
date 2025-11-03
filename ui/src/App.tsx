import { Toaster } from "@/components/ui/toaster";
import { Toaster as Sonner } from "@/components/ui/sonner";
import { TooltipProvider } from "@/components/ui/tooltip";
import { QueryClient, QueryClientProvider } from "@tanstack/react-query";
import { BrowserRouter, Routes, Route } from "react-router-dom";
import BaseLayout from "./layouts/BaseLayout";
import './index.css';

// Pages
import Index from "./pages/Index";
import Dashboard from "./pages/Dashboard";
import IncidentHub from "./pages/IncidentHub";
import IncidentCreate from "./pages/IncidentCreate";
import IncidentDecision from "./pages/IncidentDecision";
import IncidentDetail from "./pages/IncidentDetail";
import ApprovalCard from "./pages/ApprovalCard";
import AgentNetwork from "./pages/AgentNetwork";
import Planner from "./pages/Planner";
import Scheduler from "./pages/Scheduler";
import Supply from "./pages/Supply";
import AuditConsole from "./pages/AuditConsole";
import KnowledgeCenter from "./pages/KnowledgeCenter";
import Analytics from "./pages/Analytics";
import About from "./pages/About";
import NotFound from "./pages/NotFound";
import ErrorPage from "./pages/ErrorPage";
import PrivacyPolicy from "./pages/PrivacyPolicy";

const queryClient = new QueryClient();

const App = () => (
  <QueryClientProvider client={queryClient}>
    <TooltipProvider>
      <Toaster />
      <Sonner />
      <BrowserRouter>
        <Routes>
          <Route element={<BaseLayout />}>
            <Route path="/" element={<Index />} />
            <Route path="/dashboard" element={<Dashboard />} />
            <Route path="/incidents" element={<IncidentHub />} />
            <Route path="/incident/create" element={<IncidentCreate />} />
            <Route path="/incident/:id/decision" element={<IncidentDecision />} />
            <Route path="/incident/:id" element={<IncidentDetail />} />
            <Route path="/incident/:id/approval" element={<ApprovalCard />} />
            <Route path="/agents" element={<AgentNetwork />} />
            <Route path="/planner" element={<Planner />} />
            <Route path="/scheduler" element={<Scheduler />} />
            <Route path="/supply" element={<Supply />} />
            <Route path="/audit" element={<AuditConsole />} />
            <Route path="/knowledge" element={<KnowledgeCenter />} />
            <Route path="/analytics" element={<Analytics />} />
            <Route path="/about" element={<About />} />
            <Route path="/privacy" element={<PrivacyPolicy />} />
            <Route path="/error" element={<ErrorPage />} />
            <Route path="*" element={<NotFound />} />
          </Route>
        </Routes>
      </BrowserRouter>
    </TooltipProvider>
  </QueryClientProvider>
);

export default App;
