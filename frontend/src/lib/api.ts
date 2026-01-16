import axios from 'axios';

const API_BASE_URL = process.env.NEXT_PUBLIC_API_URL || 'http://localhost:12000';

const api = axios.create({
  baseURL: API_BASE_URL,
  headers: {
    'Content-Type': 'application/json',
  },
});

export interface SalesOrderHeader {
  SalesOrderID: number;
  InvoiceNumber: string;
  OrderDate: string;
  ShipDate: string;
  CustomerID: string;
  CustomerName: string;
  BillToName: string;
  BillToCompany: string;
  BillToAddress: string;
  BillToCity: string;
  BillToState: string;
  BillToZip: string;
  BillToPhone: string;
  ShipToName: string;
  ShipToCompany: string;
  ShipToAddress: string;
  ShipToCity: string;
  ShipToState: string;
  ShipToZip: string;
  ShipToPhone: string;
  Salesperson: string;
  PONumber: string;
  ShipVia: string;
  FOB: string;
  Terms: string;
  SubTotal: number;
  TaxRate: number;
  TaxAmount: number;
  ShippingHandling: number;
  OtherCharges: number;
  TotalDue: number;
  Status: string;
  Comments: string;
  SourceDocument: string;
  ExtractionConfidence: number;
  CreatedAt: string;
  UpdatedAt: string;
  ProcessedAt: string;
}

export interface SalesOrderDetail {
  SalesOrderDetailID: number;
  SalesOrderID: number;
  LineNumber: number;
  ItemNumber: string;
  ProductCode: string;
  Description: string;
  Quantity: number;
  UnitPrice: number;
  Discount: number;
  LineTotal: number;
  CreatedAt: string;
  UpdatedAt: string;
}

export interface SalesOrder {
  header: SalesOrderHeader;
  details: SalesOrderDetail[];
}

export interface DashboardStats {
  total_orders: number;
  total_revenue: number;
  by_status: Record<string, number>;
  recent_orders: number;
  avg_confidence: number;
  top_customers: Array<{ name: string; orders: number; total: number }>;
}

export interface ProcessingLog {
  LogID: number;
  SalesOrderID: number;
  Action: string;
  OldValue: string;
  NewValue: string;
  FieldName: string;
  UserID: string;
  CreatedAt: string;
  InvoiceNumber?: string;
}

export interface DocumentQueueItem {
  QueueID: number;
  FileName: string;
  FilePath: string;
  FileSize: number;
  FileType: string;
  Status: string;
  ErrorMessage: string;
  SalesOrderID: number;
  ProcessingStarted: string;
  ProcessingCompleted: string;
  CreatedAt: string;
}

// Health check
export const checkHealth = async () => {
  const response = await api.get('/api/health');
  return response.data;
};

// Upload document
export const uploadDocument = async (file: File) => {
  const formData = new FormData();
  formData.append('file', file);
  
  const response = await api.post('/api/upload', formData, {
    headers: {
      'Content-Type': 'multipart/form-data',
    },
  });
  return response.data;
};

// Upload multiple documents
export const uploadBatch = async (files: File[]) => {
  const formData = new FormData();
  files.forEach(file => formData.append('files', file));
  
  const response = await api.post('/api/upload/batch', formData, {
    headers: {
      'Content-Type': 'multipart/form-data',
    },
  });
  return response.data;
};

// Get all orders
export const getOrders = async (params?: {
  limit?: number;
  offset?: number;
  search?: string;
  status?: string;
}) => {
  const response = await api.get('/api/orders', { params });
  return response.data;
};

// Get single order
export const getOrder = async (orderId: number): Promise<SalesOrder> => {
  const response = await api.get(`/api/orders/${orderId}`);
  return response.data;
};

// Update order header
export const updateOrder = async (orderId: number, data: Partial<SalesOrderHeader>) => {
  const response = await api.put(`/api/orders/${orderId}`, data);
  return response.data;
};

// Update order detail
export const updateOrderDetail = async (orderId: number, detailId: number, data: Partial<SalesOrderDetail>) => {
  const response = await api.put(`/api/orders/${orderId}/details/${detailId}`, data);
  return response.data;
};

// Delete order
export const deleteOrder = async (orderId: number) => {
  const response = await api.delete(`/api/orders/${orderId}`);
  return response.data;
};

// Update order status
export const updateOrderStatus = async (orderId: number, status: string) => {
  const response = await api.put(`/api/orders/${orderId}/status`, { status });
  return response.data;
};

// Get dashboard stats
export const getDashboardStats = async (): Promise<DashboardStats> => {
  const response = await api.get('/api/dashboard/stats');
  return response.data;
};

// Get processing logs
export const getLogs = async (orderId?: number, limit?: number): Promise<{ logs: ProcessingLog[] }> => {
  const params: Record<string, any> = {};
  if (orderId) params.order_id = orderId;
  if (limit) params.limit = limit;
  
  const response = await api.get('/api/logs', { params });
  return response.data;
};

// Get document queue
export const getQueue = async (limit?: number): Promise<{ queue: DocumentQueueItem[] }> => {
  const response = await api.get('/api/queue', { params: { limit } });
  return response.data;
};

// Export orders to CSV
export const exportOrders = () => {
  window.open(`${API_BASE_URL}/api/export/orders`, '_blank');
};

// Export single order to JSON
export const exportOrder = (orderId: number) => {
  window.open(`${API_BASE_URL}/api/export/order/${orderId}`, '_blank');
};

// Get uploaded file URL
export const getUploadUrl = (filename: string) => {
  return `${API_BASE_URL}/api/uploads/${filename}`;
};

export default api;
