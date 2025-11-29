import Link from 'next/link';

export default function Home() {
  return (
    <div className="min-h-screen bg-gradient-to-br from-blue-50 to-indigo-100 p-8">
      <div className="max-w-4xl mx-auto">
        <header className="text-center mb-12">
          <h1 className="text-5xl font-bold text-gray-800 mb-4">
            🌍 Travel Companion
          </h1>
          <p className="text-xl text-gray-600 max-w-2xl mx-auto">
            Your intelligent travel planning assistant, powered by universal memory
          </p>
        </header>

        <div className="grid md:grid-cols-2 lg:grid-cols-3 gap-6 mb-12">
          <div className="bg-white rounded-xl shadow-lg p-6 hover:shadow-xl transition-shadow">
            <div className="text-3xl mb-4">📍</div>
            <h3 className="text-xl font-semibold mb-2">Plan Your Journey</h3>
            <p className="text-gray-600">Discover amazing destinations and create personalized itineraries</p>
          </div>

          <div className="bg-white rounded-xl shadow-lg p-6 hover:shadow-xl transition-shadow">
            <div className="text-3xl mb-4">💰</div>
            <h3 className="text-xl font-semibold mb-2">Budget Management</h3>
            <p className="text-gray-600">Track expenses and manage your travel budget efficiently</p>
          </div>

          <div className="bg-white rounded-xl shadow-lg p-6 hover:shadow-xl transition-shadow">
            <div className="text-3xl mb-4">🗺️</div>
            <h3 className="text-xl font-semibold mb-2">Smart Recommendations</h3>
            <p className="text-gray-600">Get AI-powered suggestions based on your preferences</p>
          </div>
        </div>

        {/* Demo Trip Card */}
        <div className="bg-white rounded-xl shadow-lg p-8 mb-8">
          <h2 className="text-2xl font-bold mb-6 text-center">Demo Trip</h2>
          <div className="bg-gradient-to-r from-pink-500 to-orange-500 rounded-lg p-6 text-white mb-6">
            <h3 className="text-xl font-semibold mb-2">🗾 Tokyo Adventure</h3>
            <p className="mb-4">Nov 1-10, 2025 • With Yuki & Hina</p>
            <Link 
              href="/trip/tokyo-2025" 
              className="inline-block bg-white text-gray-800 px-6 py-2 rounded-lg font-semibold hover:bg-gray-100 transition-colors"
            >
              View Dashboard →
            </Link>
          </div>
        </div>

        <div className="bg-white rounded-xl shadow-lg p-8">
          <h2 className="text-2xl font-bold mb-6 text-center">Ready to Start Your Adventure?</h2>
          <div className="flex flex-col sm:flex-row gap-4 justify-center">
            <Link 
              href="/trip/tokyo-2025"
              className="bg-blue-600 text-white px-8 py-3 rounded-lg font-semibold hover:bg-blue-700 transition-colors text-center"
            >
              View Demo Trip
            </Link>
            <button className="border-2 border-blue-600 text-blue-600 px-8 py-3 rounded-lg font-semibold hover:bg-blue-50 transition-colors">
              Create New Trip
            </button>
          </div>
        </div>

        <footer className="mt-12 text-center text-gray-500">
          <p>Powered by Universal Memory & MCP Integration</p>
        </footer>
      </div>
    </div>
  );
}
