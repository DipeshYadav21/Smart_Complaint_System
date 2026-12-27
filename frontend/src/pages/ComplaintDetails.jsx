
import { useEffect, useState } from "react";
import { Link, useNavigate, useParams } from "react-router-dom";
import axios from "axios";

function ComplaintDetails() {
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
        setLoading(true);

        const response = await axios.get(
          `http://127.0.0.1:8000/viewcomplaints/${complaint_id}`,
          {
            headers: {
              Authorization: `Bearer ${token}`,
            },
          }
        );

        setComplaint(response.data);

      } catch (err) {
        console.log("Complaint Details Error:", err);
        setError(
          err.response?.data?.message ||
          err.response?.data?.detail ||
          "Unable to load complaint details."
        );

      } finally {
        setLoading(false);
      }
    };

    fetchComplaint();
  }, [complaint_id, token, navigate]);

  const getStatusStyle = (status) => {
    switch (status?.toLowerCase()) {
      case "pending":
        return "bg-amber-100 text-amber-700";

      case "in progress":
        return "bg-blue-100 text-blue-700";

      case "resolved":
        return "bg-green-100 text-green-700";

      default:
        return "bg-slate-100 text-slate-700";
    }
  };

  return (
    <div className="min-h-screen bg-slate-100">

      {/* Navbar */}
      <nav className="bg-slate-900 text-white px-6 py-4">
        <div className="max-w-6xl mx-auto flex justify-between items-center">
          <h1 className="text-xl font-bold">
            Smart<span className="text-blue-400">Complaint</span>
          </h1>

          <Link
            to="/student/dashboard"
            className="text-sm text-slate-300 hover:text-white"
          >
            Back to Dashboard
          </Link>
        </div>
      </nav>

      <main className="max-w-4xl mx-auto px-5 py-10">

        <div className="mb-7">
          <h2 className="text-3xl font-bold text-slate-800">
            Complaint Details
          </h2>

          <p className="text-slate-500 mt-2">
            View the information and current status of your complaint.
          </p>
        </div>

        {loading ? (
          <div className="bg-white rounded-xl p-10 text-center text-slate-500">
            Loading complaint details...
          </div>
        ) : error ? (
          <div className="bg-red-50 border border-red-200 text-red-600 rounded-xl p-5">
            {error}
          </div>
        ) : complaint ? (

          <div className="bg-white rounded-xl shadow-sm border border-slate-200 p-6 sm:p-8">

            <div className="flex flex-col sm:flex-row justify-between gap-4 border-b border-slate-200 pb-6">

              <div>
                <p className="text-sm text-slate-500">
                  Complaint ID
                </p>

                <h3 className="text-2xl font-bold text-slate-800 mt-1">
                  #{complaint.id}
                </h3>
              </div>

              <div>
                <span
                  className={`inline-block px-4 py-2 rounded-full text-sm font-semibold ${getStatusStyle(complaint.status)}`}
                >
                  {complaint.status}
                </span>
              </div>

            </div>

            <div className="py-6 border-b border-slate-200">
              <p className="text-sm text-slate-500 mb-2">
                Complaint Title
              </p>

              <h3 className="text-xl font-semibold text-slate-800">
                {complaint.title}
              </h3>
            </div>

            <div className="py-6 border-b border-slate-200">
              <p className="text-sm text-slate-500 mb-2">
                Category
              </p>

              <p className="text-slate-800 font-medium">
                {complaint.category}
              </p>
            </div>

            <div className="py-6">
              <p className="text-sm text-slate-500 mb-2">
                Description
              </p>

              <p className="text-slate-700 leading-relaxed whitespace-pre-wrap">
                {complaint.description}
              </p>
            </div>

            <div className="pt-5 border-t border-slate-200">
              <Link
                to="/student/dashboard"
                className="inline-block bg-blue-600 hover:bg-blue-700 text-white px-5 py-3 rounded-lg font-semibold"
              >
                Back to My Complaints
              </Link>
            </div>

          </div>

        ) : null}

      </main>
    </div>
  );
}

export default ComplaintDetails;
