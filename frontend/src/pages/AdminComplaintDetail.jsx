import { useEffect, useState } from "react";
import { useNavigate, useParams } from "react-router-dom";
import axios from "axios";

function AdminComplaintDetails() {
  const { complaint_id } = useParams();
  const navigate = useNavigate();

  const [complaint, setComplaint] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  const token = localStorage.getItem("access_token");

  useEffect(() => {
    const fetchComplaint = async () => {
      if (!token) {
        navigate("/login");
        return;
      }

      try {
        const response = await axios.get(
          `http://127.0.0.1:8000/admin/complaints/${complaint_id}`,
          {
            headers: {
              Authorization: `Bearer ${token}`,
            },
          }
        );

        setComplaint(response.data);

      } catch (err) {
        if (err.response?.status === 401 || err.response?.status === 403) {
          localStorage.clear();
          navigate("/login");
        } else {
          setError(
            err.response?.data?.detail ||
            err.response?.data?.message ||
            "Failed to load complaint details."
          );
        }
      } finally {
        setLoading(false);
      }
    };

    fetchComplaint();
  }, [complaint_id, token, navigate]);

  const getStatusStyle = (status) => {
    switch (status) {
      case "Pending":
        return "bg-yellow-100 text-yellow-700";
      case "In Progress":
        return "bg-blue-100 text-blue-700";
      case "Resolved":
        return "bg-green-100 text-green-700";
      default:
        return "bg-slate-100 text-slate-700";
    }
  };

  if (loading) {
    return (
      <div className="min-h-screen flex items-center justify-center bg-slate-50">
        Loading complaint details...
      </div>
    );
  }

  if (error) {
    return (
      <div className="min-h-screen flex flex-col items-center justify-center bg-slate-50 gap-4">
        <p className="text-red-600">{error}</p>
        <button
          onClick={() => navigate("/admin/dashboard")}
          className="text-blue-600 hover:underline"
        >
          Back to Dashboard
        </button>
      </div>
    );
  }

  if (!complaint) return null;

  return (
    <div className="min-h-screen bg-slate-50 px-4 py-10">

      <div className="max-w-3xl mx-auto">

        <button
          onClick={() => navigate("/admin/dashboard")}
          className="text-blue-600 hover:underline mb-6"
        >
          ← Back to Dashboard
        </button>

        <div className="bg-white rounded-2xl shadow-sm border border-slate-200 p-6 md:p-8">

          <div className="flex flex-wrap justify-between items-center gap-3 mb-6">

            <h1 className="text-2xl font-bold text-slate-800">
              Complaint Details
            </h1>

            <span className={`px-4 py-2 rounded-full text-sm font-semibold ${getStatusStyle(complaint.status)}`}>
              {complaint.status}
            </span>

          </div>

          <div className="space-y-5">

            <div>
              <p className="text-sm text-slate-500">Complaint ID</p>
              <p className="font-semibold text-slate-800">
                #{complaint.id}
              </p>
            </div>

            <div>
              <p className="text-sm text-slate-500">Student Name</p>
              <p className="font-semibold text-slate-800">
                {complaint.student_name}
              </p>
            </div>

            <div>
              <p className="text-sm text-slate-500">Title</p>
              <p className="font-semibold text-slate-800">
                {complaint.title}
              </p>
            </div>

            <div>
              <p className="text-sm text-slate-500">Category</p>
              <p className="font-semibold text-slate-800">
                {complaint.category}
              </p>
            </div>

            <div>
              <p className="text-sm text-slate-500 mb-2">Description</p>
              <div className="bg-slate-50 border border-slate-200 rounded-lg p-4 text-slate-700 whitespace-pre-wrap">
                {complaint.description}
              </div>
            </div>

          </div>

        </div>

      </div>
    </div>
  );
}

export default AdminComplaintDetails;