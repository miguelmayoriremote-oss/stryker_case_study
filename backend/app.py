import os
import uuid
from datetime import datetime
from flask import Flask, request, jsonify, send_from_directory
from flask_cors import CORS
from flask_socketio import SocketIO, emit
from werkzeug.utils import secure_filename

from config import Config
from database import (
    init_db, insert_sales_order, update_sales_order_header, update_sales_order_detail,
    get_sales_order, get_all_sales_orders, get_processing_log, delete_sales_order,
    get_dashboard_stats, add_document_to_queue, update_document_queue, get_document_queue
)
from document_processor import extract_invoice

# Initialize Flask app
app = Flask(__name__)
app.config.from_object(Config)
Config.init_app()

# Enable CORS for all routes
CORS(app, resources={r"/*": {"origins": "*"}}, supports_credentials=True)

# Initialize SocketIO for real-time updates
socketio = SocketIO(app, cors_allowed_origins="*", async_mode='eventlet')

def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in Config.ALLOWED_EXTENSIONS

# ==================== Health Check ====================
@app.route('/api/health', methods=['GET'])
def health_check():
    return jsonify({
        'status': 'healthy',
        'timestamp': datetime.now().isoformat(),
        'version': '1.0.0'
    })

# ==================== Document Upload & Processing ====================
@app.route('/api/upload', methods=['POST'])
def upload_document():
    """Upload and process a document"""
    if 'file' not in request.files:
        return jsonify({'error': 'No file provided'}), 400
    
    file = request.files['file']
    if file.filename == '':
        return jsonify({'error': 'No file selected'}), 400
    
    if not allowed_file(file.filename):
        return jsonify({'error': f'File type not allowed. Allowed types: {", ".join(Config.ALLOWED_EXTENSIONS)}'}), 400
    
    try:
        # Generate unique filename
        original_filename = secure_filename(file.filename)
        unique_filename = f"{uuid.uuid4()}_{original_filename}"
        file_path = os.path.join(Config.UPLOAD_FOLDER, unique_filename)
        
        # Save file
        file.save(file_path)
        file_size = os.path.getsize(file_path)
        file_type = original_filename.rsplit('.', 1)[1].lower()
        
        # Add to processing queue
        queue_id = add_document_to_queue(original_filename, file_path, file_size, file_type)
        
        # Emit processing started event
        socketio.emit('processing_started', {
            'queue_id': queue_id,
            'filename': original_filename,
            'status': 'processing'
        })
        
        # Update queue status
        update_document_queue(queue_id, 'processing')
        
        # Extract invoice data
        extracted_data = extract_invoice(file_path)
        
        # Add source document reference
        extracted_data['header']['source_document'] = unique_filename
        
        # Save to database
        sales_order_id = insert_sales_order(
            extracted_data['header'],
            extracted_data['line_items']
        )
        
        # Update queue with success
        update_document_queue(queue_id, 'completed', sales_order_id)
        
        # Get the complete saved order
        saved_order = get_sales_order(sales_order_id)
        
        # Emit processing completed event
        socketio.emit('processing_completed', {
            'queue_id': queue_id,
            'sales_order_id': sales_order_id,
            'filename': original_filename,
            'status': 'completed',
            'data': saved_order
        })
        
        return jsonify({
            'success': True,
            'message': 'Document processed successfully',
            'queue_id': queue_id,
            'sales_order_id': sales_order_id,
            'data': saved_order
        })
        
    except Exception as e:
        # Update queue with failure
        if 'queue_id' in locals():
            update_document_queue(queue_id, 'failed', error_message=str(e))
            socketio.emit('processing_failed', {
                'queue_id': queue_id,
                'error': str(e)
            })
        
        return jsonify({'error': str(e)}), 500

@app.route('/api/upload/batch', methods=['POST'])
def upload_batch():
    """Upload multiple documents for batch processing"""
    if 'files' not in request.files:
        return jsonify({'error': 'No files provided'}), 400
    
    files = request.files.getlist('files')
    results = []
    
    for file in files:
        if file.filename == '' or not allowed_file(file.filename):
            results.append({
                'filename': file.filename,
                'success': False,
                'error': 'Invalid file'
            })
            continue
        
        try:
            original_filename = secure_filename(file.filename)
            unique_filename = f"{uuid.uuid4()}_{original_filename}"
            file_path = os.path.join(Config.UPLOAD_FOLDER, unique_filename)
            
            file.save(file_path)
            file_size = os.path.getsize(file_path)
            file_type = original_filename.rsplit('.', 1)[1].lower()
            
            queue_id = add_document_to_queue(original_filename, file_path, file_size, file_type)
            
            results.append({
                'filename': original_filename,
                'success': True,
                'queue_id': queue_id,
                'status': 'queued'
            })
            
        except Exception as e:
            results.append({
                'filename': file.filename,
                'success': False,
                'error': str(e)
            })
    
    return jsonify({
        'success': True,
        'results': results,
        'total': len(files),
        'successful': sum(1 for r in results if r['success'])
    })

@app.route('/api/process/<int:queue_id>', methods=['POST'])
def process_queued_document(queue_id):
    """Process a queued document"""
    from database import get_db_connection
    
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute('SELECT * FROM DocumentQueue WHERE QueueID = ?', (queue_id,))
    doc = cursor.fetchone()
    conn.close()
    
    if not doc:
        return jsonify({'error': 'Document not found'}), 404
    
    doc = dict(doc)
    
    if doc['Status'] == 'completed':
        return jsonify({'error': 'Document already processed'}), 400
    
    try:
        update_document_queue(queue_id, 'processing')
        socketio.emit('processing_started', {
            'queue_id': queue_id,
            'filename': doc['FileName'],
            'status': 'processing'
        })
        
        extracted_data = extract_invoice(doc['FilePath'])
        extracted_data['header']['source_document'] = os.path.basename(doc['FilePath'])
        
        sales_order_id = insert_sales_order(
            extracted_data['header'],
            extracted_data['line_items']
        )
        
        update_document_queue(queue_id, 'completed', sales_order_id)
        saved_order = get_sales_order(sales_order_id)
        
        socketio.emit('processing_completed', {
            'queue_id': queue_id,
            'sales_order_id': sales_order_id,
            'filename': doc['FileName'],
            'status': 'completed',
            'data': saved_order
        })
        
        return jsonify({
            'success': True,
            'sales_order_id': sales_order_id,
            'data': saved_order
        })
        
    except Exception as e:
        update_document_queue(queue_id, 'failed', error_message=str(e))
        socketio.emit('processing_failed', {
            'queue_id': queue_id,
            'error': str(e)
        })
        return jsonify({'error': str(e)}), 500

# ==================== Sales Orders CRUD ====================
@app.route('/api/orders', methods=['GET'])
def list_orders():
    """Get all sales orders with pagination and filtering"""
    limit = request.args.get('limit', 20, type=int)
    offset = request.args.get('offset', 0, type=int)
    search = request.args.get('search', None)
    status = request.args.get('status', None)
    
    result = get_all_sales_orders(limit, offset, search, status)
    return jsonify(result)

@app.route('/api/orders/<int:order_id>', methods=['GET'])
def get_order(order_id):
    """Get a specific sales order with details"""
    order = get_sales_order(order_id)
    if not order:
        return jsonify({'error': 'Order not found'}), 404
    return jsonify(order)

@app.route('/api/orders/<int:order_id>', methods=['PUT'])
def update_order(order_id):
    """Update a sales order header"""
    data = request.get_json()
    if not data:
        return jsonify({'error': 'No data provided'}), 400
    
    try:
        # Map frontend field names to database column names
        field_mapping = {
            'invoiceNumber': 'InvoiceNumber',
            'orderDate': 'OrderDate',
            'shipDate': 'ShipDate',
            'customerId': 'CustomerID',
            'customerName': 'CustomerName',
            'billToName': 'BillToName',
            'billToCompany': 'BillToCompany',
            'billToAddress': 'BillToAddress',
            'billToCity': 'BillToCity',
            'billToState': 'BillToState',
            'billToZip': 'BillToZip',
            'billToPhone': 'BillToPhone',
            'shipToName': 'ShipToName',
            'shipToCompany': 'ShipToCompany',
            'shipToAddress': 'ShipToAddress',
            'shipToCity': 'ShipToCity',
            'shipToState': 'ShipToState',
            'shipToZip': 'ShipToZip',
            'shipToPhone': 'ShipToPhone',
            'salesperson': 'Salesperson',
            'poNumber': 'PONumber',
            'shipVia': 'ShipVia',
            'fob': 'FOB',
            'terms': 'Terms',
            'subTotal': 'SubTotal',
            'taxRate': 'TaxRate',
            'taxAmount': 'TaxAmount',
            'shippingHandling': 'ShippingHandling',
            'otherCharges': 'OtherCharges',
            'totalDue': 'TotalDue',
            'status': 'Status',
            'comments': 'Comments'
        }
        
        updates = {}
        for frontend_key, db_key in field_mapping.items():
            if frontend_key in data:
                updates[db_key] = data[frontend_key]
        
        if updates:
            update_sales_order_header(order_id, updates)
        
        # Emit update event
        updated_order = get_sales_order(order_id)
        socketio.emit('order_updated', {
            'sales_order_id': order_id,
            'data': updated_order
        })
        
        return jsonify({
            'success': True,
            'message': 'Order updated successfully',
            'data': updated_order
        })
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/orders/<int:order_id>/details/<int:detail_id>', methods=['PUT'])
def update_order_detail(order_id, detail_id):
    """Update a sales order line item"""
    data = request.get_json()
    if not data:
        return jsonify({'error': 'No data provided'}), 400
    
    try:
        field_mapping = {
            'itemNumber': 'ItemNumber',
            'productCode': 'ProductCode',
            'description': 'Description',
            'quantity': 'Quantity',
            'unitPrice': 'UnitPrice',
            'discount': 'Discount',
            'lineTotal': 'LineTotal'
        }
        
        updates = {}
        for frontend_key, db_key in field_mapping.items():
            if frontend_key in data:
                updates[db_key] = data[frontend_key]
        
        if updates:
            update_sales_order_detail(detail_id, updates)
        
        updated_order = get_sales_order(order_id)
        socketio.emit('order_updated', {
            'sales_order_id': order_id,
            'data': updated_order
        })
        
        return jsonify({
            'success': True,
            'message': 'Line item updated successfully',
            'data': updated_order
        })
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/orders/<int:order_id>', methods=['DELETE'])
def delete_order(order_id):
    """Delete a sales order"""
    try:
        delete_sales_order(order_id)
        socketio.emit('order_deleted', {'sales_order_id': order_id})
        return jsonify({'success': True, 'message': 'Order deleted successfully'})
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/orders/<int:order_id>/status', methods=['PUT'])
def update_order_status(order_id):
    """Update order status"""
    data = request.get_json()
    status = data.get('status')
    
    if not status:
        return jsonify({'error': 'Status is required'}), 400
    
    valid_statuses = ['Pending', 'Extracted', 'Verified', 'Approved', 'Rejected', 'Processed']
    if status not in valid_statuses:
        return jsonify({'error': f'Invalid status. Valid values: {", ".join(valid_statuses)}'}), 400
    
    try:
        update_sales_order_header(order_id, {'Status': status})
        updated_order = get_sales_order(order_id)
        socketio.emit('order_updated', {
            'sales_order_id': order_id,
            'data': updated_order
        })
        return jsonify({
            'success': True,
            'message': f'Status updated to {status}',
            'data': updated_order
        })
    except Exception as e:
        return jsonify({'error': str(e)}), 500

# ==================== Dashboard & Analytics ====================
@app.route('/api/dashboard/stats', methods=['GET'])
def dashboard_stats():
    """Get dashboard statistics"""
    stats = get_dashboard_stats()
    return jsonify(stats)

@app.route('/api/logs', methods=['GET'])
def get_logs():
    """Get processing logs"""
    order_id = request.args.get('order_id', None, type=int)
    limit = request.args.get('limit', 50, type=int)
    
    logs = get_processing_log(order_id, limit)
    return jsonify({'logs': logs})

@app.route('/api/queue', methods=['GET'])
def get_queue():
    """Get document processing queue"""
    limit = request.args.get('limit', 50, type=int)
    queue = get_document_queue(limit)
    return jsonify({'queue': queue})

# ==================== File Serving ====================
@app.route('/api/uploads/<filename>')
def serve_upload(filename):
    """Serve uploaded files"""
    return send_from_directory(Config.UPLOAD_FOLDER, filename)

# ==================== Export ====================
@app.route('/api/export/orders', methods=['GET'])
def export_orders():
    """Export orders to CSV"""
    import csv
    import io
    
    result = get_all_sales_orders(limit=10000, offset=0)
    orders = result['orders']
    
    output = io.StringIO()
    writer = csv.writer(output)
    
    # Header row
    if orders:
        writer.writerow(orders[0].keys())
        for order in orders:
            writer.writerow(order.values())
    
    output.seek(0)
    
    from flask import Response
    return Response(
        output.getvalue(),
        mimetype='text/csv',
        headers={'Content-Disposition': 'attachment; filename=sales_orders.csv'}
    )

@app.route('/api/export/order/<int:order_id>', methods=['GET'])
def export_single_order(order_id):
    """Export a single order with details to JSON"""
    order = get_sales_order(order_id)
    if not order:
        return jsonify({'error': 'Order not found'}), 404
    
    from flask import Response
    import json
    
    return Response(
        json.dumps(order, indent=2),
        mimetype='application/json',
        headers={'Content-Disposition': f'attachment; filename=order_{order_id}.json'}
    )

# ==================== WebSocket Events ====================
@socketio.on('connect')
def handle_connect():
    print('Client connected')
    emit('connected', {'status': 'connected'})

@socketio.on('disconnect')
def handle_disconnect():
    print('Client disconnected')

@socketio.on('subscribe_order')
def handle_subscribe(data):
    """Subscribe to updates for a specific order"""
    order_id = data.get('order_id')
    if order_id:
        print(f'Client subscribed to order {order_id}')

# ==================== Error Handlers ====================
@app.errorhandler(404)
def not_found(error):
    return jsonify({'error': 'Not found'}), 404

@app.errorhandler(500)
def internal_error(error):
    return jsonify({'error': 'Internal server error'}), 500

@app.errorhandler(413)
def file_too_large(error):
    return jsonify({'error': 'File too large. Maximum size is 16MB'}), 413

# ==================== Initialize ====================
if __name__ == '__main__':
    init_db()
    socketio.run(app, host='0.0.0.0', port=12000, debug=True)
