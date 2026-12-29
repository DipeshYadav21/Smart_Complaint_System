
import { useEffect, useState } from "react";
import { useNavigate } from "react-router-dom";
import axios from "axios";

function StudentDashboard() {
  const navigate = useNavigate();

  const [complaints, setComplaints] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");
  const [page, setPage] = useState(1);
  const [totalPages, setTotalPages] = useState(1);
  const [totalRecords, setTotalRecords] = useState(0);

  const token = localStorage.getItem("access_token");

  const fetchComplaints = async () => {
    if (!token) {
      navigate("/login");
      return;
    }

    try {
      setLoading(true);
      setError("");

      const response = await axios.get(
        "http://127.0.0.1:8000/mycomplaints",
        {
          params: {
            page: page,
            limit: 5,
          },
          headers: {
            Authorization: `Bearer ${token}`,
          },
        }
      );

      const data = response.data;

      setComplaints(data.complaints || []);
      setTotalRecords(data.total_records || 0);
      setTotalPages(data.total_pages || 1);

    } catch (err) {
      console.log("Dashboard Error:", err.response?.data);

      if (err.response?.status === 401) {
        localStorage.removeItem("access_token");
        localStorage.removeItem("role");
        navigate("/login");
        return;
      }

      setError(
        err.response?.data?.message ||
        err.response?.data?.detail ||
        "Unable to load complaints."
      );

    } finally {
      setLoading(false);
    }
  };

  const handleDelete = async (complaintId) => {
  const confirmDelete = window.confirm(
    "Are you sure you want to delete this complaint?"
  );

  if (!confirmDelete) return;

  try {
    const token = localStorage.getItem("access_token");

    await axios.delete(
      `http://127.0.0.1:8000/student/complaints/${complaintId}`,
      {
        headers: {
          Authorization: `Bearer ${token}`,
        },
      }
    );

    alert("Complaint deleted successfully!");

    fetchComplaints();

  } catch (err) {
    alert(
      err.response?.data?.detail ||
      err.response?.data?.message ||
      "Failed to delete complaint."
    );
  }
};

  useEffect(() => {
    fetchComplaints();
  }, [page]);

  const handleLogout = () => {
    localStorage.removeItem("access_token");
    localStorage.removeItem("role");
    navigate("/login");
  };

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

  const pendingCount = complaints.filter(
    (item) => item.status?.toLowerCase() === "pending"
  ).length;

  const progressCount = complaints.filter(
    (item) => item.status?.toLowerCase() === "in progress"
  ).length;

  const resolvedCount = complaints.filter(
    (item) => item.status?.toLowerCase() === "resolved"
  ).length;

  return (
    <div className="min-h-screen bg-slate-100">

      {/* Navbar */}
      <nav className="bg-slate-900 text-white px-6 py-4 flex justify-between items-center">
        <h1 className="text-xl font-bold">
          Smart<span className="text-blue-400">Complaint</span>
        </h1>

        <button
          onClick={handleLogout}
          className="bg-red-500 hover:bg-red-600 px-4 py-2 rounded-lg text-sm font-medium"
        >
          Logout
        </button>
      </nav>

      {/* Main Content */}
      <main className="max-w-7xl mx-auto px-5 py-8">

        <div className="flex flex-col sm:flex-row justify-between sm:items-center gap-4 mb-8">
          <div>
            <h2 className="text-3xl font-bold text-slate-800">
              Student Dashboard
            </h2>

            <p className="text-slate-500 mt-2">
              Manage and track your complaints.
            </p>
          </div>

          <button
            onClick={() => navigate("/student/create-complaint")}
            className="bg-blue-600 hover:bg-blue-700 text-white px-5 py-3 rounded-lg font-semibold"
          >
            + New Complaint
          </button>
        </div>

        {/* Error */}
        {error && (
          <div className="bg-red-50 border border-red-200 text-red-600 p-4 rounded-lg mb-6">
            {error}
          </div>
        )}

        {/* Statistics */}
        <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-5 mb-8">

          <div className="bg-white p-6 rounded-xl shadow-sm border border-slate-200">
            <p className="text-slate-500 text-sm">Total Complaints</p>
            <h3 className="text-3xl font-bold text-slate-800 mt-2">
              {totalRecords}
            </h3>
          </div>

          <div className="bg-white p-6 rounded-xl shadow-sm border border-slate-200">
            <p className="text-slate-500 text-sm">Pending</p>
            <h3 className="text-3xl font-bold text-amber-600 mt-2">
              {pendingCount}
            </h3>
          </div>

          <div className="bg-white p-6 rounded-xl shadow-sm border border-slate-200">
            <p className="text-slate-500 text-sm">In Progress</p>
            <h3 className="text-3xl font-bold text-blue-600 mt-2">
              {progressCount}
            </h3>
          </div>

          <div className="bg-white p-6 rounded-xl shadow-sm border border-slate-200">
            <p className="text-slate-500 text-sm">Resolved</p>
            <h3 className="text-3xl font-bold text-green-600 mt-2">
              {resolvedCount}
            </h3>
          </div>

        </div>

        {/* Complaints Table */}
        <div className="bg-white rounded-xl shadow-sm border border-slate-200 overflow-hidden">

          <div className="p-6 border-b border-slate-200">
            <h3 className="text-xl font-bold text-slate-800">
              My Complaints
            </h3>

            <p className="text-sm text-slate-500 mt-1">
              Your submitted complaint history.
            </p>
          </div>

          {loading ? (
            <div className="text-center py-12 text-slate-500">
              Loading complaints...
            </div>
          ) : complaints.length === 0 ? (
            <div className="text-center py-12">
              <p className="text-slate-600 font-medium">
                No complaints found.
              </p>

              <p className="text-slate-400 text-sm mt-2">
                Submit your first complaint to get started.
              </p>
            </div>
          ) : (
            <div className="overflow-x-auto">

             <table className="w-full text-left">
  <thead className="bg-slate-50 text-slate-500 text-sm">
    <tr>
      <th className="px-6 py-4">ID</th>
      <th className="px-6 py-4">Title</th>
      <th className="px-6 py-4">Category</th>
      <th className="px-6 py-4">Status</th>
      <th className="px-6 py-4">Action</th>
    </tr>
  </thead>

  <tbody className="divide-y divide-slate-100">
    {complaints.map((item) => (
      <tr key={item.id} className="hover:bg-slate-50">

        <td className="px-6 py-4 text-slate-600">
          #{item.id}
        </td>

        <td className="px-6 py-4 font-medium">
          <button
            onClick={() =>
              navigate(`/student/complaints/${item.id}`)
            }
            className="text-blue-600 hover:underline"
          >
            {item.title}
          </button>
        </td>

        <td className="px-6 py-4 text-slate-600">
          {item.category}
        </td>

        <td className="px-6 py-4">
          <span
            className={`px-3 py-1 rounded-full text-xs font-semibold ${getStatusStyle(item.status)}`}
          >
            {item.status}
          </span>
        </td>

        <td className="px-6 py-4">
  {item.status === "Pending" ? (
    <div className="flex items-center gap-3">

      <button
        onClick={() =>
          navigate(`/student/complaints/${item.id}/edit`)
        }
        className="text-blue-600 hover:text-blue-800 font-medium"
      >
        Edit
      </button>

      <button
        onClick={() => handleDelete(item.id)}
        className="text-red-600 hover:text-red-800 font-medium"
      >
        Delete
      </button>

    </div>
  ) : (
    <span className="text-slate-400 text-sm">
      Not Editable
    </span>
  )}
</td>

      </tr>
    ))}
  </tbody>
</table>

            </div>
          )}

          {/* Pagination */}
          {!loading && totalRecords > 0 && (
            <div className="flex justify-between items-center p-5 border-t border-slate-200">

              <p className="text-sm text-slate-500">
                Page {page} of {totalPages}
              </p>

              <div className="flex gap-2">

                <button
                  disabled={page === 1}
                  onClick={() => setPage(page - 1)}
                  className="px-4 py-2 border rounded-lg text-sm disabled:opacity-40 hover:bg-slate-100"
                >
                  Previous
                </button>

                <button
                  disabled={page >= totalPages}
                  onClick={() => setPage(page + 1)}
                  className="px-4 py-2 border rounded-lg text-sm disabled:opacity-40 hover:bg-slate-100"
                >
                  Next
                </button>

              </div>
            </div>
          )}

        </div>

      </main>
    </div>
  );
}

export default StudentDashboard;