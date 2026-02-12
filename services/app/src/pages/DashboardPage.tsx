import { useEffect, useState } from 'react'
import { useAuth } from '../hooks/useAuth'
import { useNavigate } from 'react-router-dom'
import api from '../api/client'

export function DashboardPage() {
  const { user, logout } = useAuth()
  const navigate = useNavigate()
  const [stats, setStats] = useState({ businesses: 0, contacts: 0, campaigns: 0 })
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    const fetchStats = async () => {
      try {
        const [businesses, contacts, campaigns] = await Promise.all([
          api.get('http://localhost:8002/businesses').catch(() => ({ data: { total: 0 } })),
          api.get('http://localhost:8003/contacts').catch(() => ({ data: { total: 0 } })),
          api.get('http://localhost:8005/campaigns').catch(() => ({ data: { total: 0 } })),
        ])
        
        setStats({
          businesses: businesses.data?.total || 0,
          contacts: contacts.data?.total || 0,
          campaigns: campaigns.data?.total || 0,
        })
      } catch (err) {
        console.error('Failed to fetch stats:', err)
      } finally {
        setLoading(false)
      }
    }

    fetchStats()
  }, [])

  const handleLogout = () => {
    logout()
    navigate('/login')
  }

  return (
    <div className="min-h-screen bg-gray-50">
      <nav className="bg-white shadow">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
          <div className="flex justify-between h-16">
            <div className="flex items-center">
              <h1 className="text-xl font-bold text-gray-900">IA Platform</h1>
            </div>
            <div className="flex items-center space-x-4">
              <span className="text-sm text-gray-600">{user?.email}</span>
              <button
                onClick={handleLogout}
                className="text-sm text-gray-600 hover:text-gray-900"
              >
                Logout
              </button>
            </div>
          </div>
        </div>
      </nav>

      <main className="max-w-7xl mx-auto py-12 px-4 sm:px-6 lg:px-8">
        <h1 className="text-3xl font-bold text-gray-900 mb-8">Dashboard</h1>

        <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
          <div className="bg-white rounded-lg shadow p-6">
            <h3 className="text-sm font-medium text-gray-500 uppercase">Businesses</h3>
            <p className="mt-2 text-3xl font-bold text-gray-900">{stats.businesses}</p>
            <button
              onClick={() => navigate('/businesses')}
              className="mt-4 text-sm text-blue-600 hover:text-blue-800"
            >
              Manage →
            </button>
          </div>

          <div className="bg-white rounded-lg shadow p-6">
            <h3 className="text-sm font-medium text-gray-500 uppercase">Contacts</h3>
            <p className="mt-2 text-3xl font-bold text-gray-900">{stats.contacts}</p>
            <button
              onClick={() => navigate('/contacts')}
              className="mt-4 text-sm text-blue-600 hover:text-blue-800"
            >
              Manage →
            </button>
          </div>

          <div className="bg-white rounded-lg shadow p-6">
            <h3 className="text-sm font-medium text-gray-500 uppercase">Campaigns</h3>
            <p className="mt-2 text-3xl font-bold text-gray-900">{stats.campaigns}</p>
            <button
              onClick={() => navigate('/campaigns')}
              className="mt-4 text-sm text-blue-600 hover:text-blue-800"
            >
              Manage →
            </button>
          </div>
        </div>

        <div className="mt-12 grid grid-cols-1 md:grid-cols-2 gap-6">
          <div className="bg-white rounded-lg shadow p-6">
            <h2 className="text-lg font-medium text-gray-900 mb-4">Quick Actions</h2>
            <div className="space-y-3">
              <button
                onClick={() => navigate('/contacts?action=import')}
                className="w-full text-left px-4 py-2 text-sm text-blue-600 hover:bg-blue-50 rounded"
              >
                Import Contacts (CSV)
              </button>
              <button
                onClick={() => navigate('/campaigns')}
                className="w-full text-left px-4 py-2 text-sm text-blue-600 hover:bg-blue-50 rounded"
              >
                Create Campaign
              </button>
              <button
                onClick={() => navigate('/whatsapp')}
                className="w-full text-left px-4 py-2 text-sm text-whatsapp hover:bg-green-50 rounded"
              >
                Setup WhatsApp
              </button>
            </div>
          </div>

          <div className="bg-white rounded-lg shadow p-6">
            <h2 className="text-lg font-medium text-gray-900 mb-4">Documentation</h2>
            <p className="text-sm text-gray-600 mb-4">
              Check out the documentation to learn about all features.
            </p>
            <a
              href="https://github.com"
              target="_blank"
              rel="noopener noreferrer"
              className="text-blue-600 hover:text-blue-800 text-sm"
            >
              View Docs →
            </a>
          </div>
        </div>
      </main>
    </div>
  )
}
