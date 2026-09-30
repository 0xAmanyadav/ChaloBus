import React, { useState, useEffect } from 'react';
import { useNavigate } from 'react-router-dom';
import { authService } from '../services/auth.service';

export default function Dashboard() {
  const [nearbyBuses, setNearbyBuses] = useState([
    { id: 101, name: 'Bus 101', distance: '1.2 km', eta: '7 min', route: 'Charbagh → Gomti Nagar' },
    { id: 205, name: 'Bus 205', distance: '2.4 km', eta: '14 min', route: 'Alambagh → Hazratganj' },
  ]);
  const navigate = useNavigate();

  const handleLogout = () => {
    authService.logout();
    navigate('/login');
  };

  return (
    <div className="min-h-screen bg-gray-50">
      {/* Top Navigation Bar */}
      <nav className="bg-white shadow-sm border-b border-gray-200 px-6 py-4 flex justify-between items-center">
        <h1 className="text-xl font-bold text-blue-600">BusSaathi Passenger</h1>
        <div className="flex items-center space-x-4">
          <button 
            onClick={() => navigate('/profile')}
            className="text-sm font-medium text-gray-700 hover:text-blue-600"
          >
            Profile
          </button>
          <button
            onClick={handleLogout}
            className="rounded-lg bg-red-50 px-4 py-2 text-sm font-medium text-red-600 hover:bg-red-100 transition"
          >
            Logout
          </button>
        </div>
      </nav>

      {/* Main Content */}
      <main className="max-w-4xl mx-auto p-6">
        <div className="mb-6">
          <h2 className="text-2xl font-bold text-gray-800">Live Dashboard</h2>
          <p className="text-sm text-gray-500">Track buses operating near your location in real-time</p>
        </div>

        {/* Nearby Buses Section */}
        <div className="bg-white rounded-xl shadow-md p-6 border border-gray-100">
          <h3 className="text-lg font-semibold text-gray-800 mb-4 flex items-center gap-2">
            <span>🚌</span> Nearby Buses
          </h3>

          <div className="space-y-4">
            {nearbyBuses.map((bus) => (
              <div 
                key={bus.id} 
                className="flex items-center justify-between p-4 rounded-lg border border-gray-100 bg-gray-50 hover:bg-blue-50/50 transition"
              >
                <div>
                  <h4 className="font-bold text-gray-900 text-base">{bus.name}</h4>
                  <p className="text-xs text-gray-500">{bus.route}</p>
                </div>
                <div className="flex items-center space-x-6">
                  <div className="text-right">
                    <span className="block font-semibold text-gray-800">{bus.distance}</span>
                    <span className="text-xs text-gray-500">Distance</span>
                  </div>
                  <div className="text-right bg-blue-100 text-blue-800 px-3 py-1.5 rounded-lg">
                    <span className="block font-bold text-sm">ETA {bus.eta}</span>
                  </div>
                </div>
              </div>
            ))}
          </div>
        </div>
      </main>
    </div>
  );
}