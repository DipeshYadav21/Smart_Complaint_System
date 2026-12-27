
import { useState } from "react";
import { Link, useNavigate } from "react-router-dom";
import axios from "axios";

function CreateComplaint() {
  const navigate = useNavigate();

  const [formData, setFormData] = useState({
    title: "",
    description: "",
    category: "",
  });

  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");
  const [success, setSuccess] = useState("");

  const token = localStorage.getItem("access_token");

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

    if (!token) {
      navigate("/login");
      return;
    }

    if (
      !formData.title.trim() ||
      !formData.description.trim() ||
      !formData.category
    ) {
      setError("Please fill in all fields.");
      return;
    }

    try {
      setLoading(true);

      const response = await axios.post(
        "http://127.0.0.1:8000/create/",
        {
          title: formData.title.trim(),
          description: formData.description.trim(),
          category: formData.category,
        },
        {
          headers: {
            Authorization: `Bearer ${token}`,
          },
        }
      );

      setSuccess(
        response.data.message || "Complaint created successfully!"
      );

      setFormData({
        title: "",
        description: "",
        category: "",
      });

      setTimeout(() => {
        navigate("/student/dashboard");
      }, 1500);

    } catch (err) {
      console.log("Create Complaint Error:", err);
      console.log("Backend Response:", err.response?.data);

      if (err.response?.status === 401) {
        localStorage.removeItem("access_token");
        localStorage.removeItem("role");
        navigate("/login");
        return;
      }

      setError(
        err.response?.data?.message ||
        err.response?.data?.detail ||
        "Unable to create complaint."
      );

    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="min-h-screen bg-slate-100">

      {/* Navbar */}
      <nav className="bg-slate-900 text-white px-6 py-4 flex justify-between items-center">
        <h1 className="text-xl font-bold">
          Smart<span className="text-blue-400">Complaint</span>
        </h1>

        <Link
          to="/student/dashboard"
          className="text-sm text-slate-300 hover:text-white"
        >
          Back to Dashboard
        </Link>
      </nav>

      {/* Form */}
      <main className="max-w-3xl mx-auto px-5 py-10">

        <div className="mb-7">
          <h2 className="text-3xl font-bold text-slate-800">
            Create New Complaint
          </h2>

          <p className="text-slate-500 mt-2">
            Provide the details of your issue below.
          </p>
        </div>

        <div className="bg-white rounded-xl shadow-sm border border-slate-200 p-6 sm:p-8">

          <form onSubmit={handleSubmit}>

            {/* Title */}
            <div className="mb-6">
              <label className="block text-sm font-semibold text-slate-700 mb-2">
                Complaint Title
              </label>

              <input
                type="text"
                name="title"
                value={formData.title}
                onChange={handleChange}
                placeholder="Enter complaint title"
                className="w-full border border-slate-300 rounded-lg px-4 py-3 outline-none focus:ring-2 focus:ring-blue-500"
              />
            </div>

            {/* Category */}
            <div className="mb-6">
              <label className="block text-sm font-semibold text-slate-700 mb-2">
                Category
              </label>

              <select
                name="category"
                value={formData.category}
                onChange={handleChange}
                className="w-full border border-slate-300 rounded-lg px-4 py-3 outline-none focus:ring-2 focus:ring-blue-500 bg-white"
              >
                <option value="">Select category</option>
                <option value="Academic">Academic</option>
                <option value="Infrastructure">Infrastructure</option>
                <option value="Technical">Technical</option>
                <option value="Other">Other</option>
              </select>
            </div>

            {/* Description */}
            <div className="mb-6">
              <label className="block text-sm font-semibold text-slate-700 mb-2">
                Description
              </label>

              <textarea
                name="description"
                value={formData.description}
                onChange={handleChange}
                placeholder="Explain your issue in detail..."
                rows="5"
                className="w-full border border-slate-300 rounded-lg px-4 py-3 outline-none focus:ring-2 focus:ring-blue-500 resize-none"
              />
            </div>

            {/* Error */}
            {error && (
              <div className="bg-red-50 border border-red-200 text-red-600 p-3 rounded-lg text-sm mb-5">
                {error}
              </div>
            )}

            {/* Success */}
            {success && (
              <div className="bg-green-50 border border-green-200 text-green-700 p-3 rounded-lg text-sm mb-5">
                {success}
              </div>
            )}

            {/* Submit */}
            <div className="flex flex-col sm:flex-row gap-3">

              <button
                type="submit"
                disabled={loading}
                className="flex-1 bg-blue-600 hover:bg-blue-700 disabled:bg-blue-400 text-white font-semibold py-3 rounded-lg transition"
              >
                {loading ? "Submitting..." : "Submit Complaint"}
              </button>

              <button
                type="button"
                onClick={() => navigate("/student/dashboard")}
                className="px-6 py-3 border border-slate-300 text-slate-700 rounded-lg hover:bg-slate-50"
              >
                Cancel
              </button>

            </div>

          </form>

        </div>
      </main>
    </div>
  );
}

export default CreateComplaint;
