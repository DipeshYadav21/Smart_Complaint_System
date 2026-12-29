import { useEffect, useState } from "react";
import { useNavigate, useParams } from "react-router-dom";
import axios from "axios";

function ComplaintEdit() {
  const { complaint_id } = useParams();
  const navigate = useNavigate();

  const token = localStorage.getItem("access_token");

  const [formData, setFormData] = useState({
    title: "",
    description: "",
    category: "",
  });

  const [loading, setLoading] = useState(true);
  const [saving, setSaving] = useState(false);
  const [error, setError] = useState("");
  const [success, setSuccess] = useState("");

  const categories = [
    "Academic",
    "Infrastructure",
    "Technical",
    "Other",
  ];

  useEffect(() => {
    const fetchComplaint = async () => {
      if (!token) {
        navigate("/login");
        return;
      }

      try {
        const response = await axios.get(
          `http://127.0.0.1:8000/viewcomplaints/${complaint_id}`,
          {
            headers: {
              Authorization: `Bearer ${token}`,
            },
          }
        );

        const complaint = response.data;

        if (complaint.status !== "Pending") {
          setError("Only Pending complaints can be edited.");
          setLoading(false);
          return;
        }

        setFormData({
          title: complaint.title,
          description: complaint.description,
          category: complaint.category,
        });

      } catch (err) {
        if (err.response?.status === 401) {
          localStorage.clear();
          navigate("/login");
        } else {
          setError(
            err.response?.data?.detail ||
            err.response?.data?.message ||
            "Failed to load complaint."
          );
        }
      } finally {
        setLoading(false);
      }
    };

    fetchComplaint();
  }, [complaint_id, token, navigate]);

  const handleChange = (e) => {
    setFormData({
      ...formData,
      [e.target.name]: e.target.value,
    });
  };

  const handleSubmit = async (e) => {
    e.preventDefault();

    setError("");
    setSuccess("");

    if (
      !formData.title.trim() ||
      !formData.description.trim() ||
      !formData.category
    ) {
      setError("Please fill all fields.");
      return;
    }

    setSaving(true);

    try {
      await axios.put(
        `http://127.0.0.1:8000/editcpmplaints/${complaint_id}`,
        formData,
        {
          headers: {
            Authorization: `Bearer ${token}`,
          },
        }
      );

      setSuccess("Complaint updated successfully!");

      setTimeout(() => {
        navigate(`/student/complaints/${complaint_id}`);
      }, 1200);

    } catch (err) {
      setError(
        err.response?.data?.detail ||
        err.response?.data?.message ||
        "Failed to update complaint."
      );
    } finally {
      setSaving(false);
    }
  };

  if (loading) {
    return (
      <div className="min-h-screen flex items-center justify-center bg-slate-50">
        <p className="text-slate-600 font-medium">
          Loading complaint...
        </p>
      </div>
    );
  }

  return (
    <div className="min-h-screen bg-slate-50 px-4 py-10">

      <div className="max-w-3xl mx-auto">

        <button
          onClick={() =>
            navigate(`/student/complaints/${complaint_id}`)
          }
          className="text-blue-600 hover:underline mb-6"
        >
          ← Back to Complaint
        </button>

        <div className="bg-white rounded-2xl shadow-sm border border-slate-200 p-6 md:p-8">

          <h1 className="text-2xl font-bold text-slate-800">
            Edit Complaint
          </h1>

          <p className="text-slate-500 mt-2 mb-6">
            Update your complaint details below.
          </p>

          {error && (
            <div className="bg-red-50 text-red-600 border border-red-200 rounded-lg p-3 mb-5">
              {error}
            </div>
          )}

          {success && (
            <div className="bg-green-50 text-green-600 border border-green-200 rounded-lg p-3 mb-5">
              {success}
            </div>
          )}

          {!error.includes("Only Pending") && (
            <form onSubmit={handleSubmit} className="space-y-5">

              <div>
                <label className="block text-sm font-semibold text-slate-700 mb-2">
                  Complaint Title
                </label>

                <input
                  type="text"
                  name="title"
                  value={formData.title}
                  onChange={handleChange}
                  className="w-full border border-slate-300 rounded-lg px-4 py-3 outline-none focus:ring-2 focus:ring-blue-500"
                  placeholder="Enter complaint title"
                  required
                />
              </div>

              <div>
                <label className="block text-sm font-semibold text-slate-700 mb-2">
                  Category
                </label>

                <select
                  name="category"
                  value={formData.category}
                  onChange={handleChange}
                  className="w-full border border-slate-300 rounded-lg px-4 py-3 outline-none focus:ring-2 focus:ring-blue-500"
                  required
                >
                  <option value="">Select Category</option>

                  {categories.map((category) => (
                    <option key={category} value={category}>
                      {category}
                    </option>
                  ))}
                </select>
              </div>

              <div>
                <label className="block text-sm font-semibold text-slate-700 mb-2">
                  Description
                </label>

                <textarea
                  name="description"
                  value={formData.description}
                  onChange={handleChange}
                  rows="5"
                  className="w-full border border-slate-300 rounded-lg px-4 py-3 outline-none focus:ring-2 focus:ring-blue-500 resize-none"
                  placeholder="Describe your complaint"
                  required
                />
              </div>

              <div className="flex flex-col sm:flex-row gap-3 pt-3">

                <button
                  type="submit"
                  disabled={saving || !!success}
                  className="bg-blue-600 hover:bg-blue-700 text-white font-semibold px-6 py-3 rounded-lg disabled:opacity-50"
                >
                  {saving ? "Saving..." : "Save Changes"}
                </button>

                <button
                  type="button"
                  onClick={() =>
                    navigate(`/student/complaints/${complaint_id}`)
                  }
                  className="border border-slate-300 text-slate-700 px-6 py-3 rounded-lg hover:bg-slate-50"
                >
                  Cancel
                </button>

              </div>

            </form>
          )}

        </div>
      </div>
    </div>
  );
}

export default ComplaintEdit;