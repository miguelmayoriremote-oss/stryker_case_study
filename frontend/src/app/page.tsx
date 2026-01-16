'use client';

import React, { useState, useEffect, useCallback } from 'react';
import { 
  FileText, Upload, BarChart3, Settings, 
  Menu, X, Bell, RefreshCw, Zap, Database,
  ChevronRight, ExternalLink
} from 'lucide-react';
import FileUpload from '@/components/FileUpload';
import OrderList from '@/components/OrderList';
import OrderDetail from '@/components/OrderDetail';
import Dashboard from '@/components/Dashboard';
import ProcessingStatus from '@/components/ProcessingStatus';
import { getSocket } from '@/lib/socket';
import { checkHealth } from '@/lib/api';

type TabType = 'dashboard' | 'upload' | 'orders' | 'scaling';

export default function Home() {
  const [activeTab, setActiveTab] = useState<TabType>('dashboard');
  const [selectedOrderId, setSelectedOrderId] = useState<number | null>(null);
  const [refreshTrigger, setRefreshTrigger] = useState(0);
  const [sidebarOpen, setSidebarOpen] = useState(true);
  const [notifications, setNotifications] = useState<string[]>([]);
  const [apiStatus, setApiStatus] = useState<'checking' | 'online' | 'offline'>('checking');
  const [recentUpload, setRecentUpload] = useState<any>(null);

  useEffect(() => {
    // Check API health
    const checkApi = async () => {
      try {
        await checkHealth();
        setApiStatus('online');
      } catch {
        setApiStatus('offline');
      }
    };
    checkApi();
    const healthInterval = setInterval(checkApi, 30000);

    // Setup WebSocket
    const socket = getSocket();
    
    socket.on('processing_completed', (data) => {
      setNotifications(prev => [...prev, `Invoice ${data.filename} processed successfully`]);
      setRefreshTrigger(prev => prev + 1);
      setRecentUpload(data);
      setTimeout(() => setNotifications(prev => prev.slice(1)), 5000);
    });

    socket.on('processing_failed', (data) => {
      setNotifications(prev => [...prev, `Failed to process: ${data.error}`]);
      setTimeout(() => setNotifications(prev => prev.slice(1)), 5000);
    });

    return () => {
      clearInterval(healthInterval);
      socket.off('processing_completed');
      socket.off('processing_failed');
    };
  }, []);

  const handleUploadComplete = useCallback((data: any) => {
    setRefreshTrigger(prev => prev + 1);
    setRecentUpload(data);
    if (data.sales_order_id) {
      setSelectedOrderId(data.sales_order_id);
    }
  }, []);

  const handleSelectOrder = useCallback((orderId: number) => {
    setSelectedOrderId(orderId);
  }, []);

  const handleCloseDetail = useCallback(() => {
    setSelectedOrderId(null);
  }, []);

  const handleOrderUpdate = useCallback(() => {
    setRefreshTrigger(prev => prev + 1);
  }, []);

  const navItems = [
    { id: 'dashboard', label: 'Dashboard', icon: BarChart3 },
    { id: 'upload', label: 'Upload Invoice', icon: Upload },
    { id: 'orders', label: 'Sales Orders', icon: FileText },
    { id: 'scaling', label: 'Scaling Strategy', icon: Zap },
  ];

  return (
    <div className="min-h-screen bg-gray-50 flex">
      {/* Sidebar */}
      <aside className={`
        fixed lg:static inset-y-0 left-0 z-40
        w-64 bg-white border-r border-gray-200 
        transform transition-transform duration-200 ease-in-out
        ${sidebarOpen ? 'translate-x-0' : '-translate-x-full lg:translate-x-0 lg:w-20'}
      `}>
        <div className="flex flex-col h-full">
          {/* Logo */}
          <div className="px-6 py-5 border-b border-gray-200">
            <div className="flex items-center space-x-3">
              <div className="p-2 bg-primary-600 rounded-xl">
                <FileText className="w-6 h-6 text-white" />
              </div>
              {sidebarOpen && (
                <div>
                  <h1 className="text-lg font-bold text-gray-900">InvoiceAI</h1>
                  <p className="text-xs text-gray-500">Document Extraction</p>
                </div>
              )}
            </div>
          </div>

          {/* Navigation */}
          <nav className="flex-1 px-4 py-6 space-y-2">
            {navItems.map(item => (
              <button
                key={item.id}
                onClick={() => setActiveTab(item.id as TabType)}
                className={`
                  w-full flex items-center space-x-3 px-4 py-3 rounded-xl
                  transition-all duration-200
                  ${activeTab === item.id 
                    ? 'bg-primary-50 text-primary-700 font-medium' 
                    : 'text-gray-600 hover:bg-gray-100'
                  }
                `}
              >
                <item.icon className="w-5 h-5" />
                {sidebarOpen && <span>{item.label}</span>}
              </button>
            ))}
          </nav>

          {/* API Status */}
          <div className="px-4 py-4 border-t border-gray-200">
            <div className={`
              flex items-center space-x-2 px-4 py-2 rounded-lg
              ${apiStatus === 'online' ? 'bg-green-50' : apiStatus === 'offline' ? 'bg-red-50' : 'bg-gray-50'}
            `}>
              <div className={`
                w-2 h-2 rounded-full
                ${apiStatus === 'online' ? 'bg-green-500' : apiStatus === 'offline' ? 'bg-red-500' : 'bg-gray-400'}
              `} />
              {sidebarOpen && (
                <span className={`text-sm ${
                  apiStatus === 'online' ? 'text-green-700' : 
                  apiStatus === 'offline' ? 'text-red-700' : 'text-gray-600'
                }`}>
                  API {apiStatus === 'checking' ? 'Checking...' : apiStatus}
                </span>
              )}
            </div>
          </div>
        </div>
      </aside>

      {/* Main Content */}
      <main className="flex-1 flex flex-col min-h-screen">
        {/* Header */}
        <header className="bg-white border-b border-gray-200 px-6 py-4">
          <div className="flex items-center justify-between">
            <div className="flex items-center space-x-4">
              <button
                onClick={() => setSidebarOpen(!sidebarOpen)}
                className="p-2 text-gray-600 hover:bg-gray-100 rounded-lg lg:hidden"
              >
                {sidebarOpen ? <X className="w-5 h-5" /> : <Menu className="w-5 h-5" />}
              </button>
              <div>
                <h2 className="text-xl font-bold text-gray-900">
                  {navItems.find(n => n.id === activeTab)?.label}
                </h2>
                <p className="text-sm text-gray-500">
                  {activeTab === 'dashboard' && 'Overview of your invoice processing'}
                  {activeTab === 'upload' && 'Upload and process new invoices'}
                  {activeTab === 'orders' && 'View and manage extracted data'}
                  {activeTab === 'scaling' && 'Production deployment strategies'}
                </p>
              </div>
            </div>

            <div className="flex items-center space-x-3">
              {/* Notifications */}
              {notifications.length > 0 && (
                <div className="relative">
                  <Bell className="w-5 h-5 text-gray-600" />
                  <span className="absolute -top-1 -right-1 w-4 h-4 bg-red-500 text-white text-xs rounded-full flex items-center justify-center">
                    {notifications.length}
                  </span>
                </div>
              )}
              
              <button
                onClick={() => setRefreshTrigger(prev => prev + 1)}
                className="p-2 text-gray-600 hover:bg-gray-100 rounded-lg"
                title="Refresh"
              >
                <RefreshCw className="w-5 h-5" />
              </button>
            </div>
          </div>
        </header>

        {/* Notifications Toast */}
        {notifications.length > 0 && (
          <div className="fixed top-4 right-4 z-50 space-y-2">
            {notifications.map((msg, idx) => (
              <div
                key={idx}
                className="bg-green-600 text-white px-4 py-3 rounded-lg shadow-lg animate-fade-in flex items-center space-x-2"
              >
                <Bell className="w-4 h-4" />
                <span>{msg}</span>
              </div>
            ))}
          </div>
        )}

        {/* Content */}
        <div className="flex-1 p-6 overflow-auto">
          {activeTab === 'dashboard' && (
            <div className="space-y-6">
              <Dashboard refreshTrigger={refreshTrigger} />
              <ProcessingStatus refreshTrigger={refreshTrigger} />
            </div>
          )}

          {activeTab === 'upload' && (
            <div className="max-w-4xl mx-auto space-y-6">
              <div className="bg-white rounded-xl shadow-sm border border-gray-200 p-6">
                <h3 className="text-lg font-semibold text-gray-800 mb-4">
                  Upload Invoice Document
                </h3>
                <FileUpload 
                  onUploadComplete={handleUploadComplete}
                  onUploadStart={() => {}}
                />
              </div>

              {/* Recent Upload Result */}
              {recentUpload && recentUpload.data && (
                <div className="bg-white rounded-xl shadow-sm border border-gray-200 p-6 animate-fade-in">
                  <div className="flex items-center justify-between mb-4">
                    <h3 className="text-lg font-semibold text-gray-800">
                      Extraction Result
                    </h3>
                    <button
                      onClick={() => setSelectedOrderId(recentUpload.sales_order_id)}
                      className="flex items-center space-x-1 text-primary-600 hover:text-primary-700"
                    >
                      <span className="text-sm">View Details</span>
                      <ChevronRight className="w-4 h-4" />
                    </button>
                  </div>
                  
                  <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
                    <div className="p-4 bg-gray-50 rounded-lg">
                      <p className="text-xs text-gray-500 uppercase">Invoice #</p>
                      <p className="text-lg font-semibold text-gray-900">
                        {recentUpload.data.header?.InvoiceNumber || '-'}
                      </p>
                    </div>
                    <div className="p-4 bg-gray-50 rounded-lg">
                      <p className="text-xs text-gray-500 uppercase">Customer</p>
                      <p className="text-lg font-semibold text-gray-900">
                        {recentUpload.data.header?.CustomerName || '-'}
                      </p>
                    </div>
                    <div className="p-4 bg-gray-50 rounded-lg">
                      <p className="text-xs text-gray-500 uppercase">Total</p>
                      <p className="text-lg font-semibold text-gray-900">
                        ${(recentUpload.data.header?.TotalDue || 0).toLocaleString()}
                      </p>
                    </div>
                    <div className="p-4 bg-gray-50 rounded-lg">
                      <p className="text-xs text-gray-500 uppercase">Confidence</p>
                      <p className="text-lg font-semibold text-gray-900">
                        {recentUpload.data.header?.ExtractionConfidence || 0}%
                      </p>
                    </div>
                  </div>

                  {recentUpload.data.details && recentUpload.data.details.length > 0 && (
                    <div className="mt-4">
                      <p className="text-sm font-medium text-gray-700 mb-2">
                        Line Items ({recentUpload.data.details.length})
                      </p>
                      <div className="overflow-x-auto">
                        <table className="w-full text-sm">
                          <thead className="bg-gray-100">
                            <tr>
                              <th className="px-3 py-2 text-left">Item</th>
                              <th className="px-3 py-2 text-left">Description</th>
                              <th className="px-3 py-2 text-right">Qty</th>
                              <th className="px-3 py-2 text-right">Price</th>
                              <th className="px-3 py-2 text-right">Total</th>
                            </tr>
                          </thead>
                          <tbody>
                            {recentUpload.data.details.slice(0, 5).map((item: any, idx: number) => (
                              <tr key={idx} className="border-b border-gray-100">
                                <td className="px-3 py-2">{item.ItemNumber || '-'}</td>
                                <td className="px-3 py-2">{item.Description || '-'}</td>
                                <td className="px-3 py-2 text-right">{item.Quantity}</td>
                                <td className="px-3 py-2 text-right">${item.UnitPrice?.toFixed(2)}</td>
                                <td className="px-3 py-2 text-right">${item.LineTotal?.toFixed(2)}</td>
                              </tr>
                            ))}
                          </tbody>
                        </table>
                      </div>
                    </div>
                  )}
                </div>
              )}

              {/* Sample Invoices Info */}
              <div className="bg-blue-50 rounded-xl p-6 border border-blue-200">
                <h4 className="font-semibold text-blue-800 mb-2">Sample Invoices Available</h4>
                <p className="text-sm text-blue-700 mb-3">
                  We've generated 5 different invoice templates for demonstration:
                </p>
                <ul className="text-sm text-blue-600 space-y-1">
                  <li>• Classic Blue Header - Traditional business invoice</li>
                  <li>• Modern Minimalist - Clean, contemporary design</li>
                  <li>• Professional Green - Consulting services invoice</li>
                  <li>• Retail Orange - Product/supply invoice</li>
                  <li>• Medical Purple - Healthcare supplies invoice</li>
                </ul>
                <p className="text-xs text-blue-500 mt-3">
                  Find them in the /sample_invoices folder
                </p>
              </div>
            </div>
          )}

          {activeTab === 'orders' && (
            <OrderList 
              onSelectOrder={handleSelectOrder}
              refreshTrigger={refreshTrigger}
            />
          )}

          {activeTab === 'scaling' && (
            <div className="max-w-4xl mx-auto space-y-6">
              <div className="bg-white rounded-xl shadow-sm border border-gray-200 p-6">
                <h3 className="text-xl font-bold text-gray-900 mb-6 flex items-center space-x-2">
                  <Zap className="w-6 h-6 text-primary-600" />
                  <span>Production Scaling Strategy</span>
                </h3>

                {/* Architecture Overview */}
                <div className="mb-8">
                  <h4 className="text-lg font-semibold text-gray-800 mb-4">Current Architecture</h4>
                  <div className="bg-gray-50 rounded-xl p-6">
                    <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
                      <div className="text-center p-4 bg-white rounded-lg border border-gray-200">
                        <div className="w-12 h-12 bg-blue-100 rounded-xl mx-auto mb-3 flex items-center justify-center">
                          <Upload className="w-6 h-6 text-blue-600" />
                        </div>
                        <h5 className="font-medium text-gray-800">Frontend</h5>
                        <p className="text-sm text-gray-500">Next.js / React</p>
                      </div>
                      <div className="text-center p-4 bg-white rounded-lg border border-gray-200">
                        <div className="w-12 h-12 bg-green-100 rounded-xl mx-auto mb-3 flex items-center justify-center">
                          <Zap className="w-6 h-6 text-green-600" />
                        </div>
                        <h5 className="font-medium text-gray-800">Backend</h5>
                        <p className="text-sm text-gray-500">Flask + SocketIO</p>
                      </div>
                      <div className="text-center p-4 bg-white rounded-lg border border-gray-200">
                        <div className="w-12 h-12 bg-purple-100 rounded-xl mx-auto mb-3 flex items-center justify-center">
                          <Database className="w-6 h-6 text-purple-600" />
                        </div>
                        <h5 className="font-medium text-gray-800">Database</h5>
                        <p className="text-sm text-gray-500">SQLite</p>
                      </div>
                    </div>
                  </div>
                </div>

                {/* Scaling Strategies */}
                <div className="space-y-6">
                  <h4 className="text-lg font-semibold text-gray-800">Scaling Strategies</h4>
                  
                  {/* Strategy 1 */}
                  <div className="border border-gray-200 rounded-xl p-5">
                    <div className="flex items-start space-x-4">
                      <div className="p-2 bg-blue-100 rounded-lg">
                        <span className="text-blue-600 font-bold">1</span>
                      </div>
                      <div className="flex-1">
                        <h5 className="font-semibold text-gray-800">Database Migration</h5>
                        <p className="text-sm text-gray-600 mt-1">
                          Migrate from SQLite to PostgreSQL or MySQL for production workloads.
                          Consider Amazon RDS or Google Cloud SQL for managed database services.
                        </p>
                        <div className="mt-3 flex flex-wrap gap-2">
                          <span className="px-2 py-1 bg-gray-100 text-gray-600 text-xs rounded">PostgreSQL</span>
                          <span className="px-2 py-1 bg-gray-100 text-gray-600 text-xs rounded">Amazon RDS</span>
                          <span className="px-2 py-1 bg-gray-100 text-gray-600 text-xs rounded">Read Replicas</span>
                        </div>
                      </div>
                    </div>
                  </div>

                  {/* Strategy 2 */}
                  <div className="border border-gray-200 rounded-xl p-5">
                    <div className="flex items-start space-x-4">
                      <div className="p-2 bg-green-100 rounded-lg">
                        <span className="text-green-600 font-bold">2</span>
                      </div>
                      <div className="flex-1">
                        <h5 className="font-semibold text-gray-800">Async Processing Queue</h5>
                        <p className="text-sm text-gray-600 mt-1">
                          Implement message queues (Redis/RabbitMQ/SQS) for document processing.
                          Use Celery workers for distributed task processing.
                        </p>
                        <div className="mt-3 flex flex-wrap gap-2">
                          <span className="px-2 py-1 bg-gray-100 text-gray-600 text-xs rounded">Redis</span>
                          <span className="px-2 py-1 bg-gray-100 text-gray-600 text-xs rounded">Celery</span>
                          <span className="px-2 py-1 bg-gray-100 text-gray-600 text-xs rounded">AWS SQS</span>
                        </div>
                      </div>
                    </div>
                  </div>

                  {/* Strategy 3 */}
                  <div className="border border-gray-200 rounded-xl p-5">
                    <div className="flex items-start space-x-4">
                      <div className="p-2 bg-purple-100 rounded-lg">
                        <span className="text-purple-600 font-bold">3</span>
                      </div>
                      <div className="flex-1">
                        <h5 className="font-semibold text-gray-800">Container Orchestration</h5>
                        <p className="text-sm text-gray-600 mt-1">
                          Deploy using Kubernetes or AWS ECS for auto-scaling and high availability.
                          Use horizontal pod autoscaling based on CPU/memory metrics.
                        </p>
                        <div className="mt-3 flex flex-wrap gap-2">
                          <span className="px-2 py-1 bg-gray-100 text-gray-600 text-xs rounded">Kubernetes</span>
                          <span className="px-2 py-1 bg-gray-100 text-gray-600 text-xs rounded">Docker</span>
                          <span className="px-2 py-1 bg-gray-100 text-gray-600 text-xs rounded">AWS ECS</span>
                        </div>
                      </div>
                    </div>
                  </div>

                  {/* Strategy 4 */}
                  <div className="border border-gray-200 rounded-xl p-5">
                    <div className="flex items-start space-x-4">
                      <div className="p-2 bg-orange-100 rounded-lg">
                        <span className="text-orange-600 font-bold">4</span>
                      </div>
                      <div className="flex-1">
                        <h5 className="font-semibold text-gray-800">CDN & Object Storage</h5>
                        <p className="text-sm text-gray-600 mt-1">
                          Use S3/GCS for document storage with CloudFront/Cloud CDN for delivery.
                          Implement presigned URLs for secure file access.
                        </p>
                        <div className="mt-3 flex flex-wrap gap-2">
                          <span className="px-2 py-1 bg-gray-100 text-gray-600 text-xs rounded">AWS S3</span>
                          <span className="px-2 py-1 bg-gray-100 text-gray-600 text-xs rounded">CloudFront</span>
                          <span className="px-2 py-1 bg-gray-100 text-gray-600 text-xs rounded">Presigned URLs</span>
                        </div>
                      </div>
                    </div>
                  </div>

                  {/* Strategy 5 */}
                  <div className="border border-gray-200 rounded-xl p-5">
                    <div className="flex items-start space-x-4">
                      <div className="p-2 bg-red-100 rounded-lg">
                        <span className="text-red-600 font-bold">5</span>
                      </div>
                      <div className="flex-1">
                        <h5 className="font-semibold text-gray-800">LLM API Optimization</h5>
                        <p className="text-sm text-gray-600 mt-1">
                          Implement caching for similar documents, batch processing for efficiency,
                          and fallback to local OCR + smaller models for cost optimization.
                        </p>
                        <div className="mt-3 flex flex-wrap gap-2">
                          <span className="px-2 py-1 bg-gray-100 text-gray-600 text-xs rounded">Response Caching</span>
                          <span className="px-2 py-1 bg-gray-100 text-gray-600 text-xs rounded">Batch API</span>
                          <span className="px-2 py-1 bg-gray-100 text-gray-600 text-xs rounded">Model Fallback</span>
                        </div>
                      </div>
                    </div>
                  </div>
                </div>

                {/* Additional Document Types */}
                <div className="mt-8">
                  <h4 className="text-lg font-semibold text-gray-800 mb-4">Supporting Additional Document Types</h4>
                  <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                    {[
                      { type: 'Purchase Orders', desc: 'Extract PO details, vendor info, line items' },
                      { type: 'Receipts', desc: 'OCR for retail receipts, expense tracking' },
                      { type: 'Contracts', desc: 'Extract key terms, dates, parties involved' },
                      { type: 'Shipping Labels', desc: 'Parse tracking numbers, addresses' },
                      { type: 'Bank Statements', desc: 'Transaction extraction, reconciliation' },
                      { type: 'Tax Forms', desc: 'W-2, 1099, tax document processing' },
                    ].map(doc => (
                      <div key={doc.type} className="p-4 bg-gray-50 rounded-lg">
                        <h5 className="font-medium text-gray-800">{doc.type}</h5>
                        <p className="text-sm text-gray-500">{doc.desc}</p>
                      </div>
                    ))}
                  </div>
                </div>

                {/* Performance Metrics */}
                <div className="mt-8 p-6 bg-primary-50 rounded-xl">
                  <h4 className="text-lg font-semibold text-gray-800 mb-4">Expected Performance at Scale</h4>
                  <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
                    <div className="text-center">
                      <p className="text-3xl font-bold text-primary-600">10K+</p>
                      <p className="text-sm text-gray-600">Documents/day</p>
                    </div>
                    <div className="text-center">
                      <p className="text-3xl font-bold text-primary-600">&lt;5s</p>
                      <p className="text-sm text-gray-600">Avg. processing time</p>
                    </div>
                    <div className="text-center">
                      <p className="text-3xl font-bold text-primary-600">99.9%</p>
                      <p className="text-sm text-gray-600">Uptime SLA</p>
                    </div>
                    <div className="text-center">
                      <p className="text-3xl font-bold text-primary-600">95%+</p>
                      <p className="text-sm text-gray-600">Extraction accuracy</p>
                    </div>
                  </div>
                </div>
              </div>
            </div>
          )}
        </div>
      </main>

      {/* Order Detail Modal */}
      {selectedOrderId && (
        <OrderDetail
          orderId={selectedOrderId}
          onClose={handleCloseDetail}
          onUpdate={handleOrderUpdate}
        />
      )}
    </div>
  );
}
