import { useState } from "react";
import { Link, useNavigate } from "react-router-dom";
import axios from "axios";

function Login() {
  const navigate = useNavigate();

  const [formData, setFormData] = useState({
    email: "",
    password: "",
  });

  const [showPassword, setShowPassword] = useState(false);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");

  const handleChange = (e) => {
    setFormData({
      ...formData,
      [e.target.name]: e.target.value,
    });
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    setError("");

    if (!formData.email || !formData.password) {
      setError("Please enter email and password.");
      return;
    }

    try {
      setLoading(true);

      const response = await axios.post(
        "http://127.0.0.1:8000/login/",
        formData
      );

      console.log("Login Response:", response.data);

      const { access_token, role } = response.data;

      if (!access_token || !role) {
        throw new Error("Backend response is missing access_token or role.");
      }

      localStorage.setItem("access_token", access_token);
      localStorage.setItem("role", role);

      if (role === "admin") {
        navigate("/admin/dashboard");
      } else {
        navigate("/student/dashboard");
      }

    } catch (err) {
      console.log("Full Error:", err);
      console.log("Backend Response:", err.response?.data);
      console.log("Status Code:", err.response?.status);

      setError(
        err.response?.data?.message ||
        err.response?.data?.detail ||
        err.message ||
        "Login failed."
      );

    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="min-h-screen bg-slate-100 flex items-center justify-center px-4 py-8">

      <div className="w-full max-w-5xl bg-white rounded-2xl shadow-xl overflow-hidden grid md:grid-cols-2">

        <div className="hidden md:flex flex-col justify-between bg-slate-900 text-white p-12">

          <div>
            <h1 className="text-2xl font-bold">
              Smart<span className="text-blue-400">Complaint</span>
            </h1>

            <p className="text-slate-400 text-sm mt-2">
              Complaint Management Portal
            </p>
          </div>

          <div>
            <h2 className="text-4xl font-bold leading-tight">
              Your concerns.
              <br />
              Our priority.
            </h2>

            <p className="text-slate-300 mt-5 leading-relaxed">
              Submit complaints, track their progress and stay
              updated through one simple platform.
            </p>
          </div>

          <p className="text-slate-500 text-sm">
            Smart Complaint Management System
          </p>

        </div>

        <div className="p-8 sm:p-12">

          <h2 className="text-3xl font-bold text-slate-800">
            Welcome back
          </h2>

          <p className="text-slate-500 mt-2 mb-8">
            Sign in to access your account.
          </p>

          <form onSubmit={handleSubmit}>

            <div className="mb-5">
              <label className="block text-sm font-medium text-slate-700 mb-2">
                Email Address
              </label>

              <input
                type="email"
                name="email"
                value={formData.email}
                onChange={handleChange}
                placeholder="you@example.com"
                className="w-full border border-slate-300 rounded-lg px-4 py-3 outline-none focus:ring-2 focus:ring-blue-500"
              />
            </div>

            <div className="mb-5">
              <label className="block text-sm font-medium text-slate-700 mb-2">
                Password
              </label>

              <div className="relative">
                <input
                  type={showPassword ? "text" : "password"}
                  name="password"
                  value={formData.password}
                  onChange={handleChange}
                  placeholder="Enter your password"
                  className="w-full border border-slate-300 rounded-lg px-4 py-3 pr-20 outline-none focus:ring-2 focus:ring-blue-500"
                />

                <button
                  type="button"
                  onClick={() => setShowPassword(!showPassword)}
                  className="absolute right-4 top-3 text-sm text-blue-600 font-medium"
                >
                  {showPassword ? "Hide" : "Show"}
                </button>
              </div>
            </div>

            {error && (
              <div className="bg-red-50 text-red-600 border border-red-200 rounded-lg p-3 text-sm mb-5">
                {error}
              </div>
            )}

            <button
              type="submit"
              disabled={loading}
              className="w-full bg-blue-600 hover:bg-blue-700 disabled:bg-blue-400 text-white font-semibold py-3 rounded-lg transition duration-200"
            >
              {loading ? "Signing in..." : "Sign In"}
            </button>

          </form>

          <p className="text-center text-slate-500 text-sm mt-7">
            Don't have an account?{" "}
            <Link
              to="/register"
              className="text-blue-600 font-semibold hover:underline"
            >
              Create account
            </Link>
          </p>

        </div>
      </div>
    </div>
  );
}

export default Login;