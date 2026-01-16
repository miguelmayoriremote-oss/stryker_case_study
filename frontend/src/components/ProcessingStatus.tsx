'use client';

import React, { useState, useEffect } from 'react';
import { CheckCircle, Clock, AlertCircle, FileText, Loader2 } from 'lucide-react';
import { getQueue, DocumentQueueItem } from '@/lib/api';

interface ProcessingStatusProps {
  refreshTrigger?: number;
}

export default function ProcessingStatus({ refreshTrigger }: ProcessingStatusProps) {
  const [queue, setQueue] = useState<DocumentQueueItem[]>([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    fetchQueue();
    const interval = setInterval(fetchQueue, 5000); // Poll every 5 seconds
    return () => clearInterval(interval);
  }, [refreshTrigger]);

  const fetchQueue = async () => {
    try {
      const data = await getQueue(10);
      setQueue(data.queue);
    } catch (error) {
      console.error('Error fetching queue:', error);
    } finally {
      setLoading(false);
    }
  };

  const getStatusIcon = (status: string) => {
    switch (status) {
      case 'completed':
        return <CheckCircle className="w-5 h-5 text-green-500" />;
      case 'processing':
        return <Loader2 className="w-5 h-5 text-blue-500 animate-spin" />;
      case 'failed':
        return <AlertCircle className="w-5 h-5 text-red-500" />;
      default:
        return <Clock className="w-5 h-5 text-yellow-500" />;
    }
  };

  const getStatusBadge = (status: string) => {
    const classes: Record<string, string> = {
      'pending': 'bg-yellow-100 text-yellow-800',
      'processing': 'bg-blue-100 text-blue-800',
      'completed': 'bg-green-100 text-green-800',
      'failed': 'bg-red-100 text-red-800',
    };
    return classes[status] || 'bg-gray-100 text-gray-800';
  };

  const formatFileSize = (bytes: number) => {
    if (bytes === 0) return '0 B';
    const k = 1024;
    const sizes = ['B', 'KB', 'MB', 'GB'];
    const i = Math.floor(Math.log(bytes) / Math.log(k));
    return parseFloat((bytes / Math.pow(k, i)).toFixed(1)) + ' ' + sizes[i];
  };

  const formatTime = (dateStr: string) => {
    if (!dateStr) return '-';
    try {
      const date = new Date(dateStr);
      const now = new Date();
      const diff = now.getTime() - date.getTime();
      
      if (diff < 60000) return 'Just now';
      if (diff < 3600000) return `${Math.floor(diff / 60000)}m ago`;
      if (diff < 86400000) return `${Math.floor(diff / 3600000)}h ago`;
      return date.toLocaleDateString();
    } catch {
      return dateStr;
    }
  };

  if (loading) {
    return (
      <div className="bg-white rounded-xl p-6 shadow-sm border border-gray-200">
        <div className="animate-pulse space-y-4">
          <div className="h-6 bg-gray-200 rounded w-1/3"></div>
          {[1, 2, 3].map(i => (
            <div key={i} className="h-16 bg-gray-100 rounded"></div>
          ))}
        </div>
      </div>
    );
  }

  return (
    <div className="bg-white rounded-xl shadow-sm border border-gray-200">
      <div className="px-6 py-4 border-b border-gray-200">
        <h3 className="text-lg font-semibold text-gray-800 flex items-center space-x-2">
          <FileText className="w-5 h-5 text-primary-600" />
          <span>Recent Processing Activity</span>
        </h3>
      </div>
      
      <div className="divide-y divide-gray-100">
        {queue.length === 0 ? (
          <div className="px-6 py-8 text-center text-gray-500">
            <FileText className="w-12 h-12 mx-auto mb-3 text-gray-300" />
            <p>No documents processed yet</p>
            <p className="text-sm">Upload an invoice to get started</p>
          </div>
        ) : (
          queue.map(item => (
            <div key={item.QueueID} className="px-6 py-4 hover:bg-gray-50 transition-colors">
              <div className="flex items-center justify-between">
                <div className="flex items-center space-x-4">
                  {getStatusIcon(item.Status)}
                  <div>
                    <p className="font-medium text-gray-900 truncate max-w-xs">
                      {item.FileName}
                    </p>
                    <div className="flex items-center space-x-3 text-xs text-gray-500">
                      <span>{formatFileSize(item.FileSize)}</span>
                      <span>•</span>
                      <span>{item.FileType?.toUpperCase()}</span>
                      <span>•</span>
                      <span>{formatTime(item.CreatedAt)}</span>
                    </div>
                  </div>
                </div>
                
                <div className="flex items-center space-x-3">
                  <span className={`px-2 py-1 text-xs font-medium rounded-full ${getStatusBadge(item.Status)}`}>
                    {item.Status}
                  </span>
                  {item.SalesOrderID && (
                    <span className="text-xs text-gray-500">
                      Order #{item.SalesOrderID}
                    </span>
                  )}
                </div>
              </div>
              
              {item.ErrorMessage && (
                <div className="mt-2 p-2 bg-red-50 rounded text-xs text-red-600">
                  {item.ErrorMessage}
                </div>
              )}
            </div>
          ))
        )}
      </div>
    </div>
  );
}
