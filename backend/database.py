import sqlite3
from datetime import datetime
from config import Config

def get_db_connection():
    conn = sqlite3.connect(Config.DATABASE_PATH)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    """Initialize the database with SalesOrderHeader and SalesOrderDetail tables"""
    conn = get_db_connection()
    cursor = conn.cursor()
    
    # SalesOrderHeader table - mimics typical sales order header structure
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS SalesOrderHeader (
            SalesOrderID INTEGER PRIMARY KEY AUTOINCREMENT,
            InvoiceNumber TEXT UNIQUE,
            OrderDate TEXT,
            ShipDate TEXT,
            CustomerID TEXT,
            CustomerName TEXT,
            BillToName TEXT,
            BillToCompany TEXT,
            BillToAddress TEXT,
            BillToCity TEXT,
            BillToState TEXT,
            BillToZip TEXT,
            BillToPhone TEXT,
            ShipToName TEXT,
            ShipToCompany TEXT,
            ShipToAddress TEXT,
            ShipToCity TEXT,
            ShipToState TEXT,
            ShipToZip TEXT,
            ShipToPhone TEXT,
            Salesperson TEXT,
            PONumber TEXT,
            ShipVia TEXT,
            FOB TEXT,
            Terms TEXT,
            SubTotal REAL DEFAULT 0,
            TaxRate REAL DEFAULT 0,
            TaxAmount REAL DEFAULT 0,
            ShippingHandling REAL DEFAULT 0,
            OtherCharges REAL DEFAULT 0,
            TotalDue REAL DEFAULT 0,
            Status TEXT DEFAULT 'Pending',
            Comments TEXT,
            SourceDocument TEXT,
            ExtractionConfidence REAL DEFAULT 0,
            CreatedAt TEXT DEFAULT CURRENT_TIMESTAMP,
            UpdatedAt TEXT DEFAULT CURRENT_TIMESTAMP,
            ProcessedAt TEXT
        )
    ''')
    
    # SalesOrderDetail table - mimics typical sales order line items
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS SalesOrderDetail (
            SalesOrderDetailID INTEGER PRIMARY KEY AUTOINCREMENT,
            SalesOrderID INTEGER NOT NULL,
            LineNumber INTEGER,
            ItemNumber TEXT,
            ProductCode TEXT,
            Description TEXT,
            Quantity REAL DEFAULT 0,
            UnitPrice REAL DEFAULT 0,
            Discount REAL DEFAULT 0,
            LineTotal REAL DEFAULT 0,
            CreatedAt TEXT DEFAULT CURRENT_TIMESTAMP,
            UpdatedAt TEXT DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (SalesOrderID) REFERENCES SalesOrderHeader(SalesOrderID) ON DELETE CASCADE
        )
    ''')
    
    # ProcessingLog table - for audit trail
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS ProcessingLog (
            LogID INTEGER PRIMARY KEY AUTOINCREMENT,
            SalesOrderID INTEGER,
            Action TEXT,
            OldValue TEXT,
            NewValue TEXT,
            FieldName TEXT,
            UserID TEXT DEFAULT 'system',
            CreatedAt TEXT DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (SalesOrderID) REFERENCES SalesOrderHeader(SalesOrderID) ON DELETE CASCADE
        )
    ''')
    
    # DocumentQueue table - for tracking document processing status
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS DocumentQueue (
            QueueID INTEGER PRIMARY KEY AUTOINCREMENT,
            FileName TEXT,
            FilePath TEXT,
            FileSize INTEGER,
            FileType TEXT,
            Status TEXT DEFAULT 'pending',
            ErrorMessage TEXT,
            SalesOrderID INTEGER,
            ProcessingStarted TEXT,
            ProcessingCompleted TEXT,
            CreatedAt TEXT DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (SalesOrderID) REFERENCES SalesOrderHeader(SalesOrderID) ON DELETE SET NULL
        )
    ''')
    
    conn.commit()
    conn.close()
    print("Database initialized successfully!")

def insert_sales_order(header_data, detail_data):
    """Insert a new sales order with header and line items"""
    conn = get_db_connection()
    cursor = conn.cursor()
    
    try:
        # Insert header
        cursor.execute('''
            INSERT INTO SalesOrderHeader (
                InvoiceNumber, OrderDate, ShipDate, CustomerID, CustomerName,
                BillToName, BillToCompany, BillToAddress, BillToCity, BillToState, BillToZip, BillToPhone,
                ShipToName, ShipToCompany, ShipToAddress, ShipToCity, ShipToState, ShipToZip, ShipToPhone,
                Salesperson, PONumber, ShipVia, FOB, Terms,
                SubTotal, TaxRate, TaxAmount, ShippingHandling, OtherCharges, TotalDue,
                Status, Comments, SourceDocument, ExtractionConfidence, ProcessedAt
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        ''', (
            header_data.get('invoice_number'),
            header_data.get('order_date'),
            header_data.get('ship_date'),
            header_data.get('customer_id'),
            header_data.get('customer_name'),
            header_data.get('bill_to_name'),
            header_data.get('bill_to_company'),
            header_data.get('bill_to_address'),
            header_data.get('bill_to_city'),
            header_data.get('bill_to_state'),
            header_data.get('bill_to_zip'),
            header_data.get('bill_to_phone'),
            header_data.get('ship_to_name'),
            header_data.get('ship_to_company'),
            header_data.get('ship_to_address'),
            header_data.get('ship_to_city'),
            header_data.get('ship_to_state'),
            header_data.get('ship_to_zip'),
            header_data.get('ship_to_phone'),
            header_data.get('salesperson'),
            header_data.get('po_number'),
            header_data.get('ship_via'),
            header_data.get('fob'),
            header_data.get('terms'),
            header_data.get('subtotal', 0),
            header_data.get('tax_rate', 0),
            header_data.get('tax_amount', 0),
            header_data.get('shipping_handling', 0),
            header_data.get('other_charges', 0),
            header_data.get('total_due', 0),
            header_data.get('status', 'Extracted'),
            header_data.get('comments'),
            header_data.get('source_document'),
            header_data.get('extraction_confidence', 0),
            datetime.now().isoformat()
        ))
        
        sales_order_id = cursor.lastrowid
        
        # Insert line items
        for idx, item in enumerate(detail_data, 1):
            cursor.execute('''
                INSERT INTO SalesOrderDetail (
                    SalesOrderID, LineNumber, ItemNumber, ProductCode, Description,
                    Quantity, UnitPrice, Discount, LineTotal
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            ''', (
                sales_order_id,
                idx,
                item.get('item_number'),
                item.get('product_code'),
                item.get('description'),
                item.get('quantity', 0),
                item.get('unit_price', 0),
                item.get('discount', 0),
                item.get('line_total', 0)
            ))
        
        # Log the creation
        cursor.execute('''
            INSERT INTO ProcessingLog (SalesOrderID, Action, NewValue, FieldName)
            VALUES (?, 'CREATE', ?, 'SalesOrder')
        ''', (sales_order_id, f"Invoice {header_data.get('invoice_number')} created"))
        
        conn.commit()
        return sales_order_id
        
    except Exception as e:
        conn.rollback()
        raise e
    finally:
        conn.close()

def update_sales_order_header(sales_order_id, updates):
    """Update sales order header fields"""
    conn = get_db_connection()
    cursor = conn.cursor()
    
    try:
        # Get current values for logging
        cursor.execute('SELECT * FROM SalesOrderHeader WHERE SalesOrderID = ?', (sales_order_id,))
        current = dict(cursor.fetchone())
        
        # Build update query dynamically
        set_clauses = []
        values = []
        for key, value in updates.items():
            set_clauses.append(f"{key} = ?")
            values.append(value)
            
            # Log the change
            old_value = current.get(key)
            if old_value != value:
                cursor.execute('''
                    INSERT INTO ProcessingLog (SalesOrderID, Action, OldValue, NewValue, FieldName)
                    VALUES (?, 'UPDATE', ?, ?, ?)
                ''', (sales_order_id, str(old_value), str(value), key))
        
        set_clauses.append("UpdatedAt = ?")
        values.append(datetime.now().isoformat())
        values.append(sales_order_id)
        
        query = f"UPDATE SalesOrderHeader SET {', '.join(set_clauses)} WHERE SalesOrderID = ?"
        cursor.execute(query, values)
        
        conn.commit()
        return True
        
    except Exception as e:
        conn.rollback()
        raise e
    finally:
        conn.close()

def update_sales_order_detail(detail_id, updates):
    """Update sales order detail fields"""
    conn = get_db_connection()
    cursor = conn.cursor()
    
    try:
        set_clauses = []
        values = []
        for key, value in updates.items():
            set_clauses.append(f"{key} = ?")
            values.append(value)
        
        set_clauses.append("UpdatedAt = ?")
        values.append(datetime.now().isoformat())
        values.append(detail_id)
        
        query = f"UPDATE SalesOrderDetail SET {', '.join(set_clauses)} WHERE SalesOrderDetailID = ?"
        cursor.execute(query, values)
        
        conn.commit()
        return True
        
    except Exception as e:
        conn.rollback()
        raise e
    finally:
        conn.close()

def get_sales_order(sales_order_id):
    """Get a sales order with all its details"""
    conn = get_db_connection()
    cursor = conn.cursor()
    
    cursor.execute('SELECT * FROM SalesOrderHeader WHERE SalesOrderID = ?', (sales_order_id,))
    header = cursor.fetchone()
    
    if not header:
        conn.close()
        return None
    
    cursor.execute('SELECT * FROM SalesOrderDetail WHERE SalesOrderID = ? ORDER BY LineNumber', (sales_order_id,))
    details = cursor.fetchall()
    
    conn.close()
    
    return {
        'header': dict(header),
        'details': [dict(d) for d in details]
    }

def get_all_sales_orders(limit=100, offset=0, search=None, status=None):
    """Get all sales orders with pagination and filtering"""
    conn = get_db_connection()
    cursor = conn.cursor()
    
    query = 'SELECT * FROM SalesOrderHeader WHERE 1=1'
    params = []
    
    if search:
        query += ' AND (InvoiceNumber LIKE ? OR CustomerName LIKE ? OR CustomerID LIKE ?)'
        search_param = f'%{search}%'
        params.extend([search_param, search_param, search_param])
    
    if status:
        query += ' AND Status = ?'
        params.append(status)
    
    query += ' ORDER BY CreatedAt DESC LIMIT ? OFFSET ?'
    params.extend([limit, offset])
    
    cursor.execute(query, params)
    orders = cursor.fetchall()
    
    # Get total count
    count_query = 'SELECT COUNT(*) FROM SalesOrderHeader WHERE 1=1'
    count_params = []
    if search:
        count_query += ' AND (InvoiceNumber LIKE ? OR CustomerName LIKE ? OR CustomerID LIKE ?)'
        count_params.extend([search_param, search_param, search_param])
    if status:
        count_query += ' AND Status = ?'
        count_params.append(status)
    
    cursor.execute(count_query, count_params)
    total = cursor.fetchone()[0]
    
    conn.close()
    
    return {
        'orders': [dict(o) for o in orders],
        'total': total,
        'limit': limit,
        'offset': offset
    }

def get_processing_log(sales_order_id=None, limit=50):
    """Get processing log entries"""
    conn = get_db_connection()
    cursor = conn.cursor()
    
    if sales_order_id:
        cursor.execute('''
            SELECT * FROM ProcessingLog 
            WHERE SalesOrderID = ? 
            ORDER BY CreatedAt DESC 
            LIMIT ?
        ''', (sales_order_id, limit))
    else:
        cursor.execute('''
            SELECT pl.*, soh.InvoiceNumber 
            FROM ProcessingLog pl
            LEFT JOIN SalesOrderHeader soh ON pl.SalesOrderID = soh.SalesOrderID
            ORDER BY pl.CreatedAt DESC 
            LIMIT ?
        ''', (limit,))
    
    logs = cursor.fetchall()
    conn.close()
    
    return [dict(l) for l in logs]

def delete_sales_order(sales_order_id):
    """Delete a sales order and all related data"""
    conn = get_db_connection()
    cursor = conn.cursor()
    
    try:
        cursor.execute('DELETE FROM SalesOrderHeader WHERE SalesOrderID = ?', (sales_order_id,))
        conn.commit()
        return True
    except Exception as e:
        conn.rollback()
        raise e
    finally:
        conn.close()

def get_dashboard_stats():
    """Get statistics for dashboard"""
    conn = get_db_connection()
    cursor = conn.cursor()
    
    stats = {}
    
    # Total orders
    cursor.execute('SELECT COUNT(*) FROM SalesOrderHeader')
    stats['total_orders'] = cursor.fetchone()[0]
    
    # Total revenue
    cursor.execute('SELECT COALESCE(SUM(TotalDue), 0) FROM SalesOrderHeader')
    stats['total_revenue'] = cursor.fetchone()[0]
    
    # Orders by status
    cursor.execute('SELECT Status, COUNT(*) FROM SalesOrderHeader GROUP BY Status')
    stats['by_status'] = {row[0]: row[1] for row in cursor.fetchall()}
    
    # Recent orders (last 7 days)
    cursor.execute('''
        SELECT COUNT(*) FROM SalesOrderHeader 
        WHERE CreatedAt >= datetime('now', '-7 days')
    ''')
    stats['recent_orders'] = cursor.fetchone()[0]
    
    # Average extraction confidence
    cursor.execute('SELECT AVG(ExtractionConfidence) FROM SalesOrderHeader WHERE ExtractionConfidence > 0')
    avg_conf = cursor.fetchone()[0]
    stats['avg_confidence'] = round(avg_conf, 2) if avg_conf else 0
    
    # Top customers
    cursor.execute('''
        SELECT CustomerName, COUNT(*) as order_count, SUM(TotalDue) as total_spent
        FROM SalesOrderHeader
        WHERE CustomerName IS NOT NULL AND CustomerName != ''
        GROUP BY CustomerName
        ORDER BY total_spent DESC
        LIMIT 5
    ''')
    stats['top_customers'] = [{'name': row[0], 'orders': row[1], 'total': row[2]} for row in cursor.fetchall()]
    
    conn.close()
    return stats

def add_document_to_queue(filename, filepath, filesize, filetype):
    """Add a document to the processing queue"""
    conn = get_db_connection()
    cursor = conn.cursor()
    
    cursor.execute('''
        INSERT INTO DocumentQueue (FileName, FilePath, FileSize, FileType, Status)
        VALUES (?, ?, ?, ?, 'pending')
    ''', (filename, filepath, filesize, filetype))
    
    queue_id = cursor.lastrowid
    conn.commit()
    conn.close()
    
    return queue_id

def update_document_queue(queue_id, status, sales_order_id=None, error_message=None):
    """Update document queue status"""
    conn = get_db_connection()
    cursor = conn.cursor()
    
    if status == 'processing':
        cursor.execute('''
            UPDATE DocumentQueue 
            SET Status = ?, ProcessingStarted = ?
            WHERE QueueID = ?
        ''', (status, datetime.now().isoformat(), queue_id))
    elif status in ['completed', 'failed']:
        cursor.execute('''
            UPDATE DocumentQueue 
            SET Status = ?, SalesOrderID = ?, ErrorMessage = ?, ProcessingCompleted = ?
            WHERE QueueID = ?
        ''', (status, sales_order_id, error_message, datetime.now().isoformat(), queue_id))
    else:
        cursor.execute('''
            UPDATE DocumentQueue SET Status = ? WHERE QueueID = ?
        ''', (status, queue_id))
    
    conn.commit()
    conn.close()

def get_document_queue(limit=50):
    """Get document queue entries"""
    conn = get_db_connection()
    cursor = conn.cursor()
    
    cursor.execute('''
        SELECT * FROM DocumentQueue 
        ORDER BY CreatedAt DESC 
        LIMIT ?
    ''', (limit,))
    
    queue = cursor.fetchall()
    conn.close()
    
    return [dict(q) for q in queue]

if __name__ == '__main__':
    init_db()
