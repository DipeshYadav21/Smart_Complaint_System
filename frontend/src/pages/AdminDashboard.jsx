
import { useEffect, useState } from "react";
import { useNavigate } from "react-router-dom";
import axios from "axios";

function AdminDashboard() {
  const navigate = useNavigate();

  const [complaints, setComplaints] = useState([]);
  const [totalRecords, setTotalRecords] = useState(0);
  const [totalPages, setTotalPages] = useState(1);
  const [page, setPage] = useState(1);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");
  const [search, setSearch] = useState("");
  const [category, setCategory] = useState("");
  const [status, setStatus] = useState("");

const [stats, setStats] = useState({
  total: 0,
  pending: 0,
  in_progress: 0,
  resolved: 0
});
  const token = localStorage.getItem("access_token");

  // Fetch all complaints
  const fetchComplaints = async () => {
    try {
      setLoading(true);
      setError("");

      const response = await axios.get(
        `http://127.0.0.1:8000/viewall?page=${page}&limit=5`,
        {
          headers: {
            Authorization: `Bearer ${token}`,
          },
        }
      );

      setComplaints(response.data.complaints);
      setTotalRecords(response.data.total_records);
      setTotalPages(response.data.total_pages || 1);

    } catch (err) {
      if (
        err.response?.status === 401 ||
        err.response?.status === 403
      ) {
        localStorage.clear();
        navigate("/login");
      } else {
        setError(
          err.response?.data?.detail ||
          err.response?.data?.message ||
          "Failed to fetch complaints."
        );
      }
    } finally {
      setLoading(false);
    }
  };

  const fetchStats = async () => {
  try {
    const token = localStorage.getItem("access_token");
    

    const response = await axios.get(
      "http://127.0.0.1:8000/admin/dashboard-stats/",
      {
        headers: {
          Authorization: `Bearer ${token}`
        }
      }
    );
    console.log("Dashboard Stats:", response.data);
    setStats(response.data);

  } catch (error) {
    console.log("Error fetching dashboard stats:", error);
  }
};

  useEffect(() => {
  if (!token) {
    navigate("/login");
    return;
  }

  fetchComplaints();
  fetchStats();

}, [page]);

  // Search complaints by title
  const filteredComplaints = complaints.filter((item) =>
  item.title.toLowerCase().includes(search.toLowerCase()) &&
  (category === "" || item.category === category) &&
  (status === "" || item.status === status)
);
  // Status styling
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

  // Update complaint status
  const handleStatusChange = async (complaintId, newStatus) => {
    try {
      const response = await axios.put(
        `http://127.0.0.1:8000/complaints/${complaintId}/status`,
        {
          status: newStatus,
        },
        {
          headers: {
            Authorization: `Bearer ${token}`,
          },
        }
      );

      alert(
        response.data.message ||
        "Status updated successfully!"
      );

      fetchComplaints();
      fetchStats();

    } catch (err) {
      alert(
        err.response?.data?.detail ||
        err.response?.data?.message ||
        "Failed to update complaint status."
      );
    }
  };

  // Delete complaint
  const handleDelete = async (complaintId) => {
    const confirmDelete = window.confirm(
      "Are you sure you want to delete this complaint?"
    );

    if (!confirmDelete) return;

    try {
      const response = await axios.delete(
        `http://127.0.0.1:8000/admin/complaints/${complaintId}`,
        {
          headers: {
            Authorization: `Bearer ${token}`,
          },
        }
      );

      alert(
        response.data.message ||
        "Complaint deleted successfully!"
      );

      fetchComplaints();
      fetchStats();

    } catch (err) {
      alert(
        err.response?.data?.detail ||
        err.response?.data?.message ||
        "Failed to delete complaint."
      );
    }
  };

  // Logout
  const handleLogout = () => {
    localStorage.clear();
    navigate("/login");
  };

 

  return (
    <div className="min-h-screen bg-slate-50">

      {/* Header */}
      <header className="bg-white border-b border-slate-200 px-6 py-4">
        <div className="max-w-7xl mx-auto flex justify-between items-center">

          <div>
            <h1 className="text-xl font-bold text-slate-800">
              Admin Dashboard
            </h1>

            <p className="text-sm text-slate-500">
              Smart Complaint Management System
            </p>
          </div>

          <button
            onClick={handleLogout}
            className="bg-red-500 hover:bg-red-600 text-white px-5 py-2 rounded-lg font-medium"
          >
            Logout
          </button>

        </div>
      </header>

      <main className="max-w-7xl mx-auto px-6 py-8">

        {/* Overview */}
        <h2 className="text-2xl font-bold text-slate-800 mb-6">
          Overview
        </h2>

        <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-5">

          <div className="bg-white p-6 rounded-xl border border-slate-200">
            <p className="text-sm text-slate-500">
              Total Complaints
            </p>

            <h3 className="text-3xl font-bold mt-2 text-slate-800">
              {stats.total}
            </h3>
          </div>

          <div className="bg-white p-6 rounded-xl border border-slate-200">
            <p className="text-sm text-slate-500">
              Pending
            </p>

            <h3 className="text-3xl font-bold mt-2 text-yellow-600">
              {stats.pending}
            </h3>
          </div>

          <div className="bg-white p-6 rounded-xl border border-slate-200">
            <p className="text-sm text-slate-500">
              In Progress
            </p>

            <h3 className="text-3xl font-bold mt-2 text-blue-600">
              {stats.in_progress}
            </h3>
          </div>

          <div className="bg-white p-6 rounded-xl border border-slate-200">
            <p className="text-sm text-slate-500">
              Resolved
            </p>

            <h3 className="text-3xl font-bold mt-2 text-green-600">
              {stats.resolved}
            </h3>
          </div>

        </div>

        {/* All Complaints */}
        <div className="bg-white rounded-xl border border-slate-200 mt-8 overflow-hidden">

          <div className="px-6 py-5 border-b border-slate-200">
            <h2 className="text-lg font-bold text-slate-800">
              All Complaints
            </h2>
          </div>

          {/* Search */}
          <div className="px-6 py-4 border-b border-slate-200">
            <input
              type="text"
              placeholder="Search complaint by title..."
              value={search}
              onChange={(e) => {
  setSearch(e.target.value);
  setPage(1);
}}
              className="w-full md:w-96 px-4 py-2 border border-slate-300 rounded-lg outline-none focus:ring-2 focus:ring-blue-500"
            />

            <select
  value={category}
  onChange={(e) => {
  setCategory(e.target.value);
  setPage(1);
}}
  className="w-full md:w-60 px-4 py-2 border border-slate-300 rounded-lg mt-3 outline-none focus:ring-2 focus:ring-blue-500"
>
  <option value="">All Categories</option>
  <option value="Academic">Academic</option>
  <option value="Infrastructure">Infrastructure</option>
  <option value="Technical">Technical</option>
  <option value="Other">Other</option>
</select>

<select
  value={status}
  onChange={(e) => {
  setStatus(e.target.value);
  setPage(1);
}}
  className="w-full md:w-60 px-4 py-2 border border-slate-300 rounded-lg mt-3 outline-none focus:ring-2 focus:ring-blue-500"
>
  <option value="">All Status</option>
  <option value="Pending">Pending</option>
  <option value="In Progress">In Progress</option>
  <option value="Resolved">Resolved</option>


</select>

<button
  onClick={() => {
    setSearch("");
    setCategory("");
    setStatus("");
  }}
  className="mt-3 px-4 py-2 bg-slate-100 text-slate-700 rounded-lg hover:bg-slate-200"
>
  Clear Filters
</button>
          </div>

          {/* Loading and Error */}
          {loading ? (
            <div className="p-10 text-center text-slate-500">
              Loading complaints...
            </div>

          ) : error ? (
            <div className="p-10 text-center text-red-600">
              {error}
            </div>

          ) : complaints.length === 0 ? (
            <div className="p-10 text-center text-slate-500">
              No complaints found.
            </div>

          ) : (

            <div className="overflow-x-auto">
              <table className="w-full text-left">

                <thead className="bg-slate-50 text-slate-500 text-sm">
                  <tr>
                    <th className="px-6 py-4">ID</th>
                    <th className="px-6 py-4">Student</th>
                    <th className="px-6 py-4">Title</th>
                    <th className="px-6 py-4">Category</th>
                    <th className="px-6 py-4">Status</th>
                    <th className="px-6 py-4">Action</th>
                  </tr>
                </thead>

                <tbody className="divide-y divide-slate-100">

                  {filteredComplaints.length === 0 ? (
                    <tr>
                       <td
  colSpan="6"
  className="text-center py-8 text-slate-500"
>
  No matching complaints found.
</td>
                    </tr>

                  ) : (

                    filteredComplaints.map((item) => (
                      <tr
                        key={item.id}
                        className="hover:bg-slate-50"
                      >

                        <td className="px-6 py-4 text-slate-600">
                          #{item.id}
                        </td>

                        <td className="px-6 py-4 text-slate-700">
                          {item.student_name}
                        </td>

                        <td className="px-6 py-4 font-medium">
                          <button
                            onClick={() =>
                              navigate(`/admin/complaints/${item.id}`)
                            }
                            className="text-blue-600 hover:underline"
                          >
                            {item.title}
                          </button>
                        </td>

                        <td className="px-6 py-4 text-slate-600">
                          {item.category}
                        </td>

                        {/* Status Update */}
                        <td className="px-6 py-4">
                          <select
                            value={item.status}
                            onChange={(e) =>
                              handleStatusChange(
                                item.id,
                                e.target.value
                              )
                            }
                            className={`px-3 py-2 rounded-lg text-xs font-semibold border-0 cursor-pointer ${getStatusStyle(item.status)}`}
                          >
                            <option value="Pending">
                              Pending
                            </option>

                            <option value="In Progress">
                              In Progress
                            </option>

                            <option value="Resolved">
                              Resolved
                            </option>
                          </select>
                        </td>

                        {/* Delete Button */}
                        <td className="px-6 py-4">
                          <button
                            onClick={() =>
                              handleDelete(item.id)
                            }
                            className="bg-red-500 hover:bg-red-600 text-white px-3 py-2 rounded-lg text-sm"
                          >
                            Delete
                          </button>
                        </td>

                      </tr>
                    ))

                  )}

                </tbody>

              </table>
            </div>

          )}

          {/* Pagination */}
          {!loading && !error && complaints.length > 0 && (
            <div className="px-6 py-4 border-t border-slate-200 flex justify-between items-center">

              <p className="text-sm text-slate-500">
                Page {page} of {totalPages}
              </p>
             <div className="flex items-center gap-3">

  <button
    disabled={page === 1}
    onClick={() => setPage(page - 1)}
    className="px-4 py-2 border rounded-lg disabled:opacity-40 hover:bg-slate-100"
  >
    Previous
  </button>

  <span className="text-sm font-medium text-slate-700">
    Page {page} of {totalPages || 1}
  </span>

  <button
    disabled={page >= totalPages}
    onClick={() => setPage(page + 1)}
    className="px-4 py-2 border rounded-lg disabled:opacity-40 hover:bg-slate-100"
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

export default AdminDashboard;
