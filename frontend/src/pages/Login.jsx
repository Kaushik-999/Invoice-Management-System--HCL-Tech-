import React, { useState } from "react";
import { useNavigate } from "react-router-dom";
import { FileCheck } from "lucide-react";

function Login() {
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [error, setError] = useState("");

  const navigate = useNavigate();

  function handleLogin(e) {
    e.preventDefault();

    if (
      email === "admin@gmail.com" &&
      password === "admin123"
    ) {
      localStorage.setItem("user", email);
      navigate("/dashboard");
    } else {
      setError("Invalid email or password");
    }
  }

  return (
    <div className="min-h-screen flex items-center justify-center bg-slate-100 px-4 py-8">

      <div className="bg-white p-5 sm:p-8 rounded-xl shadow-md w-full max-w-md">

        <div className="text-center mb-8">
          <FileCheck
            size={48}
            className="mx-auto text-blue-600 mb-4"
          />

          <h1 className="text-2xl font-bold">
            Invoice Intelligence
          </h1>

          <p className="text-gray-500 mt-2">
            Sign in to your account
          </p>
        </div>

        <form onSubmit={handleLogin}>

          <label className="block mb-2">
            Email Address
          </label>

          <input
            type="email"
            placeholder="Enter email"
            value={email}
            onChange={(e) => setEmail(e.target.value)}
            className="w-full border rounded-lg p-3 mb-4"
            required
          />

          <label className="block mb-2">
            Password
          </label>

          <input
            type="password"
            placeholder="Enter password"
            value={password}
            onChange={(e) => setPassword(e.target.value)}
            className="w-full border rounded-lg p-3 mb-4"
            required
          />

          {error && (
            <p className="text-red-500 mb-4">
              {error}
            </p>
          )}

          <button
            type="submit"
            className="w-full bg-blue-600 hover:bg-blue-700 text-white p-3 rounded-lg"
          >
            Sign In
          </button>

        </form>

        <p className="text-center text-gray-400 text-sm mt-6">
          Invoice Management Platform
        </p>

      </div>

    </div>
  );
}

export default Login;