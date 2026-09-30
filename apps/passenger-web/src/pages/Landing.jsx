import React from "react";
import { Link } from "react-router-dom";

export default function Landing() {
  return (
    <div className="min-h-screen bg-gray-900 text-white flex flex-col justify-between">
      {/* Navbar */}
      <nav className="flex justify-between items-center px-8 py-5 bg-blue-900/40 border-b border-blue-800/50 backdrop-blur-md">
        <h1 className="text-2xl font-bold tracking-wide flex items-center gap-2">
          <span>🚍</span> BusSaathi
        </h1>
        <div className="space-x-4">
          <Link
            to="/login"
            className="px-4 py-2 text-sm font-medium hover:text-blue-400 transition"
          >
            Login
          </Link>
          <Link
            to="/signup"
            className="rounded-lg bg-blue-600 px-4 py-2 text-sm font-medium hover:bg-blue-500 transition shadow"
          >
            Get Started
          </Link>
        </div>
      </nav>

      {/* Hero Section */}
      <main className="flex-1 flex flex-col items-center justify-center text-center px-4">
        <div className="max-w-2xl space-y-6">
          <span className="bg-blue-600/20 text-blue-400 border border-blue-500/30 text-xs px-3 py-1.5 rounded-full font-semibold uppercase tracking-wider">
            Real-Time Transport Tracking
          </span>
          <h2 className="text-4xl md:text-5xl font-extrabold tracking-tight">
            Never Miss Your Bus Again with{" "}
            <span className="text-blue-500">BusSaathi</span>
          </h2>
          <p className="text-gray-400 text-base md:text-lg">
            Track live locations, check accurate ETAs, and navigate your daily
            university or city commutes seamlessly.
          </p>
          <div className="flex justify-center space-x-4 pt-4">
            <Link
              to="/signup"
              className="rounded-xl bg-blue-600 px-6 py-3 font-semibold text-white hover:bg-blue-500 transition shadow-lg shadow-blue-600/30"
            >
              Create Account
            </Link>
            <Link
              to="/login"
              className="rounded-xl bg-gray-800 border border-gray-700 px-6 py-3 font-semibold text-gray-200 hover:bg-gray-700 transition"
            >
              Sign In
            </Link>
          </div>
        </div>
      </main>

      {/* Footer */}
      <footer className="py-6 text-center text-xs text-gray-500 border-t border-gray-800">
        © 2026 BusSaathi Technologies. Built for secure and real-time commuting.
      </footer>
    </div>
  );
}
