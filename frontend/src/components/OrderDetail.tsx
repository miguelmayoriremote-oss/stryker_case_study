'use client';

import React, { useState, useEffect } from 'react';
import { 
  X, Save, Edit2, Check, AlertCircle, FileText, 
  Download, Clock, User, MapPin, Truck, DollarSign,
  Package, History, ChevronDown, ChevronUp
} from 'lucide-react';
import { 
  getOrder, updateOrder, updateOrderDetail, updateOrderStatus,
  exportOrder, getLogs, getUploadUrl, SalesOrder, ProcessingLog 
} from '@/lib/api';

interface OrderDetailProps {
  orderId: number;
  onClose: () => void;
  onUpdate: () => void;
}

export default function OrderDetail({ orderId, onClose, onUpdate }: OrderDetailProps) {
  const [order, setOrder] = useState<SalesOrder | null>(null);
  const [logs, setLogs] = useState<ProcessingLog[]>([]);
  const [loading, setLoading] = useState(true);
  const [saving, setSaving] = useState(false);
  const [editMode, setEditMode] = useState(false);
  const [editedHeader, setEditedHeader] = useState<Record<string, any>>({});
  const [editedDetails, setEditedDetails] = useState<Record<number, Record<string, any>>>({});
  const [showLogs, setShowLogs] = useState(false);
  const [activeTab, setActiveTab] = useState<'details' | 'items' | 'document'>('details');

  useEffect(() => {
    fetchOrder();
    fetchLogs();
  }, [orderId]);

  const fetchOrder = async () => {
    setLoading(true);
    try {
      const data = await getOrder(orderId);
      setOrder(data);
      setEditedHeader({});
      setEditedDetails({});
    } catch (error) {
      console.error('Error fetching order:', error);
    } finally {
      setLoading(false);
    }
  };

  const fetchLogs = async () => {
    try {
      const data = await getLogs(orderId, 20);
      setLogs(data.logs);
    } catch (error) {
      console.error('Error fetching logs:', error);
    }
  };

  const handleHeaderChange = (field: string, value: any) => {
    setEditedHeader(prev => ({ ...prev, [field]: value }));
  };

  const handleDetailChange = (detailId: number, field: string, value: any) => {
    setEditedDetails(prev => ({
      ...prev,
      [detailId]: { ...(prev[detailId] || {}), [field]: value }
    }));
  };

  const handleSave = async () => {
    setSaving(true);
    try {
      // Save header changes
      if (Object.keys(editedHeader).length > 0) {
        await updateOrder(orderId, editedHeader);
      }
      
      // Save detail changes
      for (const [detailId, changes] of Object.entries(editedDetails)) {
        if (Object.keys(changes).length > 0) {
          await updateOrderDetail(orderId, parseInt(detailId), changes);
        }
      }
      
      await fetchOrder();
      await fetchLogs();
      setEditMode(false);
      onUpdate();
    } catch (error) {
      console.error('Error saving changes:', error);
    } finally {
      setSaving(false);
    }
  };

  const handleStatusChange = async (newStatus: string) => {
    try {
      await updateOrderStatus(orderId, newStatus);
      await fetchOrder();
      await fetchLogs();
      onUpdate();
    } catch (error) {
      console.error('Error updating status:', error);
    }
  };

  const formatCurrency = (amount: number) => {
    return new Intl.NumberFormat('en-US', {
      style: 'currency',
      currency: 'USD',
    }).format(amount || 0);
  };

  const formatDate = (dateStr: string) => {
    if (!dateStr) return '-';
    try {
      return new Date(dateStr).toLocaleString('en-US', {
        year: 'numeric',
        month: 'short',
        day: 'numeric',
        hour: '2-digit',
        minute: '2-digit',
      });
    } catch {
      return dateStr;
    }
  };

  const getStatusBadge = (status: string) => {
    const statusClasses: Record<string, string> = {
      'Pending': 'bg-yellow-100 text-yellow-800',
      'Extracted': 'bg-blue-100 text-blue-800',
      'Verified': 'bg-green-100 text-green-800',
      'Approved': 'bg-emerald-100 text-emerald-800',
      'Rejected': 'bg-red-100 text-red-800',
      'Processed': 'bg-purple-100 text-purple-800',
    };
    return statusClasses[status] || 'bg-gray-100 text-gray-800';
  };

  const EditableField = ({ 
    label, 
    field, 
    value, 
    type = 'text',
    prefix = ''
  }: { 
    label: string; 
    field: string; 
    value: any; 
    type?: string;
    prefix?: string;
  }) => {
    const editedValue = editedHeader[field];
    const displayValue = editedValue !== undefined ? editedValue : value;
    
    return (
      <div className="space-y-1">
        <label className="text-xs font-medium text-gray-500 uppercase">{label}</label>
        {editMode ? (
          <input
            type={type}
            value={displayValue || ''}
            onChange={(e) => handleHeaderChange(field, type === 'number' ? parseFloat(e.target.value) : e.target.value)}
            className="w-full px-3 py-2 border border-gray-300 rounded-lg text-sm focus:ring-2 focus:ring-primary-500 focus:border-transparent"
          />
        ) : (
          <p className="text-sm text-gray-900">
            {prefix}{type === 'number' ? formatCurrency(displayValue) : (displayValue || '-')}
          </p>
        )}
      </div>
    );
  };

  if (loading) {
    return (
      <div className="fixed inset-0 bg-black bg-opacity-50 flex items-center justify-center z-50">
        <div className="bg-white rounded-xl p-8 flex items-center space-x-3">
          <div className="animate-spin rounded-full h-8 w-8 border-b-2 border-primary-600"></div>
          <span>Loading order details...</span>
        </div>
      </div>
    );
  }

  if (!order) {
    return (
      <div className="fixed inset-0 bg-black bg-opacity-50 flex items-center justify-center z-50">
        <div className="bg-white rounded-xl p-8">
          <p className="text-red-600">Order not found</p>
          <button onClick={onClose} className="mt-4 px-4 py-2 bg-gray-100 rounded-lg">
            Close
          </button>
        </div>
      </div>
    );
  }

  const { header, details } = order;

  return (
    <div className="fixed inset-0 bg-black bg-opacity-50 flex items-center justify-center z-50 p-4">
      <div className="bg-white rounded-xl shadow-2xl w-full max-w-6xl max-h-[90vh] overflow-hidden flex flex-col">
        {/* Header */}
        <div className="px-6 py-4 border-b border-gray-200 flex items-center justify-between bg-gray-50">
          <div className="flex items-center space-x-4">
            <FileText className="w-6 h-6 text-primary-600" />
            <div>
              <h2 className="text-xl font-bold text-gray-900">
                Invoice {header.InvoiceNumber || `#${header.SalesOrderID}`}
              </h2>
              <p className="text-sm text-gray-500">
                Created: {formatDate(header.CreatedAt)}
              </p>
            </div>
          </div>
          
          <div className="flex items-center space-x-3">
            {/* Status Dropdown */}
            <select
              value={header.Status}
              onChange={(e) => handleStatusChange(e.target.value)}
              className={`px-3 py-1.5 rounded-full text-sm font-medium border-0 cursor-pointer ${getStatusBadge(header.Status)}`}
            >
              <option value="Pending">Pending</option>
              <option value="Extracted">Extracted</option>
              <option value="Verified">Verified</option>
              <option value="Approved">Approved</option>
              <option value="Rejected">Rejected</option>
              <option value="Processed">Processed</option>
            </select>
            
            {/* Confidence Badge */}
            <div className="flex items-center space-x-2 px-3 py-1.5 bg-gray-100 rounded-full">
              <div className="w-16 bg-gray-300 rounded-full h-2">
                <div
                  className={`h-2 rounded-full ${
                    header.ExtractionConfidence >= 80 ? 'bg-green-500' :
                    header.ExtractionConfidence >= 60 ? 'bg-yellow-500' : 'bg-red-500'
                  }`}
                  style={{ width: `${header.ExtractionConfidence || 0}%` }}
                />
              </div>
              <span className="text-xs font-medium text-gray-600">
                {header.ExtractionConfidence || 0}% confidence
              </span>
            </div>
            
            {/* Actions */}
            {editMode ? (
              <>
                <button
                  onClick={handleSave}
                  disabled={saving}
                  className="flex items-center space-x-1 px-4 py-2 bg-primary-600 text-white rounded-lg hover:bg-primary-700 disabled:opacity-50"
                >
                  {saving ? (
                    <div className="animate-spin rounded-full h-4 w-4 border-b-2 border-white"></div>
                  ) : (
                    <Save className="w-4 h-4" />
                  )}
                  <span>Save</span>
                </button>
                <button
                  onClick={() => { setEditMode(false); setEditedHeader({}); setEditedDetails({}); }}
                  className="px-4 py-2 text-gray-600 hover:bg-gray-100 rounded-lg"
                >
                  Cancel
                </button>
              </>
            ) : (
              <button
                onClick={() => setEditMode(true)}
                className="flex items-center space-x-1 px-4 py-2 bg-gray-100 text-gray-700 rounded-lg hover:bg-gray-200"
              >
                <Edit2 className="w-4 h-4" />
                <span>Edit</span>
              </button>
            )}
            
            <button
              onClick={() => exportOrder(orderId)}
              className="p-2 text-gray-600 hover:bg-gray-100 rounded-lg"
              title="Export JSON"
            >
              <Download className="w-5 h-5" />
            </button>
            
            <button
              onClick={onClose}
              className="p-2 text-gray-600 hover:bg-gray-100 rounded-lg"
            >
              <X className="w-5 h-5" />
            </button>
          </div>
        </div>

        {/* Tabs */}
        <div className="px-6 border-b border-gray-200">
          <div className="flex space-x-6">
            {[
              { id: 'details', label: 'Order Details', icon: FileText },
              { id: 'items', label: 'Line Items', icon: Package },
              { id: 'document', label: 'Source Document', icon: FileText },
            ].map(tab => (
              <button
                key={tab.id}
                onClick={() => setActiveTab(tab.id as any)}
                className={`flex items-center space-x-2 py-3 border-b-2 transition-colors ${
                  activeTab === tab.id
                    ? 'border-primary-600 text-primary-600'
                    : 'border-transparent text-gray-500 hover:text-gray-700'
                }`}
              >
                <tab.icon className="w-4 h-4" />
                <span className="font-medium">{tab.label}</span>
              </button>
            ))}
          </div>
        </div>

        {/* Content */}
        <div className="flex-1 overflow-y-auto p-6">
          {activeTab === 'details' && (
            <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
              {/* Invoice Info */}
              <div className="bg-gray-50 rounded-xl p-5 space-y-4">
                <h3 className="font-semibold text-gray-800 flex items-center space-x-2">
                  <FileText className="w-5 h-5 text-primary-600" />
                  <span>Invoice Information</span>
                </h3>
                <div className="grid grid-cols-2 gap-4">
                  <EditableField label="Invoice Number" field="invoiceNumber" value={header.InvoiceNumber} />
                  <EditableField label="Customer ID" field="customerId" value={header.CustomerID} />
                  <EditableField label="Order Date" field="orderDate" value={header.OrderDate} />
                  <EditableField label="Ship Date" field="shipDate" value={header.ShipDate} />
                  <EditableField label="PO Number" field="poNumber" value={header.PONumber} />
                  <EditableField label="Terms" field="terms" value={header.Terms} />
                </div>
              </div>

              {/* Customer Info */}
              <div className="bg-gray-50 rounded-xl p-5 space-y-4">
                <h3 className="font-semibold text-gray-800 flex items-center space-x-2">
                  <User className="w-5 h-5 text-primary-600" />
                  <span>Customer Information</span>
                </h3>
                <div className="grid grid-cols-2 gap-4">
                  <EditableField label="Customer Name" field="customerName" value={header.CustomerName} />
                  <EditableField label="Salesperson" field="salesperson" value={header.Salesperson} />
                </div>
              </div>

              {/* Bill To */}
              <div className="bg-gray-50 rounded-xl p-5 space-y-4">
                <h3 className="font-semibold text-gray-800 flex items-center space-x-2">
                  <MapPin className="w-5 h-5 text-primary-600" />
                  <span>Bill To</span>
                </h3>
                <div className="grid grid-cols-2 gap-4">
                  <EditableField label="Name" field="billToName" value={header.BillToName} />
                  <EditableField label="Company" field="billToCompany" value={header.BillToCompany} />
                  <EditableField label="Address" field="billToAddress" value={header.BillToAddress} />
                  <EditableField label="City" field="billToCity" value={header.BillToCity} />
                  <EditableField label="State" field="billToState" value={header.BillToState} />
                  <EditableField label="ZIP" field="billToZip" value={header.BillToZip} />
                  <EditableField label="Phone" field="billToPhone" value={header.BillToPhone} />
                </div>
              </div>

              {/* Ship To */}
              <div className="bg-gray-50 rounded-xl p-5 space-y-4">
                <h3 className="font-semibold text-gray-800 flex items-center space-x-2">
                  <Truck className="w-5 h-5 text-primary-600" />
                  <span>Ship To</span>
                </h3>
                <div className="grid grid-cols-2 gap-4">
                  <EditableField label="Name" field="shipToName" value={header.ShipToName} />
                  <EditableField label="Company" field="shipToCompany" value={header.ShipToCompany} />
                  <EditableField label="Address" field="shipToAddress" value={header.ShipToAddress} />
                  <EditableField label="City" field="shipToCity" value={header.ShipToCity} />
                  <EditableField label="State" field="shipToState" value={header.ShipToState} />
                  <EditableField label="ZIP" field="shipToZip" value={header.ShipToZip} />
                  <EditableField label="Ship Via" field="shipVia" value={header.ShipVia} />
                  <EditableField label="FOB" field="fob" value={header.FOB} />
                </div>
              </div>

              {/* Financial Summary */}
              <div className="bg-primary-50 rounded-xl p-5 space-y-4 lg:col-span-2">
                <h3 className="font-semibold text-gray-800 flex items-center space-x-2">
                  <DollarSign className="w-5 h-5 text-primary-600" />
                  <span>Financial Summary</span>
                </h3>
                <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
                  <EditableField label="Subtotal" field="subTotal" value={header.SubTotal} type="number" />
                  <EditableField label="Tax Rate (%)" field="taxRate" value={header.TaxRate} type="number" />
                  <EditableField label="Tax Amount" field="taxAmount" value={header.TaxAmount} type="number" />
                  <EditableField label="Shipping" field="shippingHandling" value={header.ShippingHandling} type="number" />
                </div>
                <div className="pt-4 border-t border-primary-200">
                  <div className="flex justify-between items-center">
                    <span className="text-lg font-semibold text-gray-800">Total Due</span>
                    <span className="text-2xl font-bold text-primary-700">
                      {formatCurrency(header.TotalDue)}
                    </span>
                  </div>
                </div>
              </div>

              {/* Comments */}
              {header.Comments && (
                <div className="bg-gray-50 rounded-xl p-5 lg:col-span-2">
                  <h3 className="font-semibold text-gray-800 mb-2">Comments</h3>
                  {editMode ? (
                    <textarea
                      value={editedHeader.comments !== undefined ? editedHeader.comments : header.Comments}
                      onChange={(e) => handleHeaderChange('comments', e.target.value)}
                      className="w-full px-3 py-2 border border-gray-300 rounded-lg text-sm focus:ring-2 focus:ring-primary-500"
                      rows={3}
                    />
                  ) : (
                    <p className="text-sm text-gray-600">{header.Comments}</p>
                  )}
                </div>
              )}
            </div>
          )}

          {activeTab === 'items' && (
            <div className="space-y-4">
              <div className="overflow-x-auto">
                <table className="w-full">
                  <thead className="bg-gray-50">
                    <tr>
                      <th className="px-4 py-3 text-left text-xs font-medium text-gray-500 uppercase">#</th>
                      <th className="px-4 py-3 text-left text-xs font-medium text-gray-500 uppercase">Item #</th>
                      <th className="px-4 py-3 text-left text-xs font-medium text-gray-500 uppercase">Description</th>
                      <th className="px-4 py-3 text-right text-xs font-medium text-gray-500 uppercase">Qty</th>
                      <th className="px-4 py-3 text-right text-xs font-medium text-gray-500 uppercase">Unit Price</th>
                      <th className="px-4 py-3 text-right text-xs font-medium text-gray-500 uppercase">Discount</th>
                      <th className="px-4 py-3 text-right text-xs font-medium text-gray-500 uppercase">Total</th>
                    </tr>
                  </thead>
                  <tbody className="divide-y divide-gray-200">
                    {details.map((item, index) => {
                      const edited = editedDetails[item.SalesOrderDetailID] || {};
                      return (
                        <tr key={item.SalesOrderDetailID} className="hover:bg-gray-50">
                          <td className="px-4 py-3 text-sm text-gray-500">{index + 1}</td>
                          <td className="px-4 py-3">
                            {editMode ? (
                              <input
                                type="text"
                                value={edited.itemNumber !== undefined ? edited.itemNumber : item.ItemNumber}
                                onChange={(e) => handleDetailChange(item.SalesOrderDetailID, 'itemNumber', e.target.value)}
                                className="w-full px-2 py-1 border border-gray-300 rounded text-sm"
                              />
                            ) : (
                              <span className="text-sm font-medium text-gray-900">{item.ItemNumber || '-'}</span>
                            )}
                          </td>
                          <td className="px-4 py-3">
                            {editMode ? (
                              <input
                                type="text"
                                value={edited.description !== undefined ? edited.description : item.Description}
                                onChange={(e) => handleDetailChange(item.SalesOrderDetailID, 'description', e.target.value)}
                                className="w-full px-2 py-1 border border-gray-300 rounded text-sm"
                              />
                            ) : (
                              <span className="text-sm text-gray-600">{item.Description || '-'}</span>
                            )}
                          </td>
                          <td className="px-4 py-3 text-right">
                            {editMode ? (
                              <input
                                type="number"
                                value={edited.quantity !== undefined ? edited.quantity : item.Quantity}
                                onChange={(e) => handleDetailChange(item.SalesOrderDetailID, 'quantity', parseFloat(e.target.value))}
                                className="w-20 px-2 py-1 border border-gray-300 rounded text-sm text-right"
                              />
                            ) : (
                              <span className="text-sm text-gray-900">{item.Quantity}</span>
                            )}
                          </td>
                          <td className="px-4 py-3 text-right">
                            {editMode ? (
                              <input
                                type="number"
                                step="0.01"
                                value={edited.unitPrice !== undefined ? edited.unitPrice : item.UnitPrice}
                                onChange={(e) => handleDetailChange(item.SalesOrderDetailID, 'unitPrice', parseFloat(e.target.value))}
                                className="w-24 px-2 py-1 border border-gray-300 rounded text-sm text-right"
                              />
                            ) : (
                              <span className="text-sm text-gray-900">{formatCurrency(item.UnitPrice)}</span>
                            )}
                          </td>
                          <td className="px-4 py-3 text-right">
                            {editMode ? (
                              <input
                                type="number"
                                step="0.01"
                                value={edited.discount !== undefined ? edited.discount : item.Discount}
                                onChange={(e) => handleDetailChange(item.SalesOrderDetailID, 'discount', parseFloat(e.target.value))}
                                className="w-20 px-2 py-1 border border-gray-300 rounded text-sm text-right"
                              />
                            ) : (
                              <span className="text-sm text-gray-500">{formatCurrency(item.Discount)}</span>
                            )}
                          </td>
                          <td className="px-4 py-3 text-right">
                            <span className="text-sm font-medium text-gray-900">{formatCurrency(item.LineTotal)}</span>
                          </td>
                        </tr>
                      );
                    })}
                  </tbody>
                  <tfoot className="bg-gray-50">
                    <tr>
                      <td colSpan={6} className="px-4 py-3 text-right font-medium text-gray-700">
                        Subtotal:
                      </td>
                      <td className="px-4 py-3 text-right font-bold text-gray-900">
                        {formatCurrency(header.SubTotal)}
                      </td>
                    </tr>
                  </tfoot>
                </table>
              </div>
            </div>
          )}

          {activeTab === 'document' && (
            <div className="space-y-4">
              {header.SourceDocument ? (
                <div className="flex flex-col items-center">
                  <p className="text-sm text-gray-500 mb-4">
                    Source: {header.SourceDocument}
                  </p>
                  <div className="border border-gray-200 rounded-xl overflow-hidden max-w-3xl">
                    <img
                      src={getUploadUrl(header.SourceDocument)}
                      alt="Source Document"
                      className="max-w-full h-auto"
                      onError={(e) => {
                        (e.target as HTMLImageElement).src = '/placeholder-document.png';
                      }}
                    />
                  </div>
                </div>
              ) : (
                <div className="text-center py-12 text-gray-500">
                  <FileText className="w-12 h-12 mx-auto mb-4 text-gray-300" />
                  <p>No source document available</p>
                </div>
              )}
            </div>
          )}
        </div>

        {/* Audit Log Toggle */}
        <div className="border-t border-gray-200">
          <button
            onClick={() => setShowLogs(!showLogs)}
            className="w-full px-6 py-3 flex items-center justify-between text-gray-600 hover:bg-gray-50"
          >
            <div className="flex items-center space-x-2">
              <History className="w-4 h-4" />
              <span className="font-medium">Audit Log ({logs.length} entries)</span>
            </div>
            {showLogs ? <ChevronUp className="w-4 h-4" /> : <ChevronDown className="w-4 h-4" />}
          </button>
          
          {showLogs && (
            <div className="px-6 pb-4 max-h-48 overflow-y-auto">
              {logs.length === 0 ? (
                <p className="text-sm text-gray-500 py-2">No log entries</p>
              ) : (
                <div className="space-y-2">
                  {logs.map(log => (
                    <div key={log.LogID} className="flex items-start space-x-3 text-sm py-2 border-b border-gray-100">
                      <Clock className="w-4 h-4 text-gray-400 mt-0.5" />
                      <div className="flex-1">
                        <p className="text-gray-700">
                          <span className="font-medium">{log.Action}</span>
                          {log.FieldName && <span className="text-gray-500"> on {log.FieldName}</span>}
                        </p>
                        {log.OldValue && log.NewValue && (
                          <p className="text-xs text-gray-500">
                            Changed from "{log.OldValue}" to "{log.NewValue}"
                          </p>
                        )}
                        <p className="text-xs text-gray-400">{formatDate(log.CreatedAt)}</p>
                      </div>
                    </div>
                  ))}
                </div>
              )}
            </div>
          )}
        </div>
      </div>
    </div>
  );
}
