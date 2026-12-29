import { BrowserRouter, Routes, Route } from "react-router-dom";
import Login from "./pages/Login";
import Register from "./pages/Register";
import StudentDashboard from "./pages/StudentDashboard";
import CreateComplaint from "./pages/CreateComplaint";
import ComplaintDetails from "./pages/ComplaintDetails";
import ComplaintEdit from "./pages/ComplaintEdit";
import AdminDashboard from "./pages/AdminDashboard";

import AdminComplaintDetail from "./pages/AdminComplaintDetail";
function App() {
  return (
    <BrowserRouter>
      <Routes>
        <Route path="/" element={<h1>Smart Complaint System</h1>} />
        <Route path="/login" element={<Login />} />
        <Route path="/register" element={<Register />} />
        <Route path="/student/dashboard" element={<StudentDashboard />} />
        <Route path="/admin/dashboard" element={<AdminDashboard/>} />


        <Route
  path="/student/complaints/:complaint_id"
  element={<ComplaintDetails />}
/>
        
        <Route
  path="/student/create-complaint"
  element={<CreateComplaint />}
/>

<Route
  path="/student/complaints/:complaint_id/edit"
  element={<ComplaintEdit />}
/>
<Route
  path="/admin/complaints/:complaint_id"
  element={<AdminComplaintDetail />}
/>


        <Route path="/admin/dashboard" element={<h1>Admin Dashboard</h1>} />
      </Routes>
    </BrowserRouter>
  );
}

export default App;