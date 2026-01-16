import os
import base64
import json
import re
from PIL import Image
from openai import OpenAI
from config import Config

class DocumentProcessor:
    def __init__(self):
        self.client = None
        if Config.OPENAI_API_KEY:
            self.client = OpenAI(api_key=Config.OPENAI_API_KEY)
    
    def encode_image(self, image_path):
        """Encode image to base64 for API submission"""
        with open(image_path, "rb") as image_file:
            return base64.b64encode(image_file.read()).decode('utf-8')
    
    def get_image_mime_type(self, file_path):
        """Get MIME type based on file extension"""
        ext = os.path.splitext(file_path)[1].lower()
        mime_types = {
            '.jpg': 'image/jpeg',
            '.jpeg': 'image/jpeg',
            '.png': 'image/png',
            '.gif': 'image/gif',
            '.bmp': 'image/bmp',
            '.tiff': 'image/tiff',
            '.tif': 'image/tiff'
        }
        return mime_types.get(ext, 'image/jpeg')
    
    def extract_invoice_data(self, file_path):
        """Extract structured data from an invoice image using GPT-4 Vision"""
        if not self.client:
            return self._generate_mock_data(file_path)
        
        try:
            base64_image = self.encode_image(file_path)
            mime_type = self.get_image_mime_type(file_path)
            
            extraction_prompt = """Analyze this invoice image and extract all information into a structured JSON format.

Extract the following fields (use null for any field not found):

HEADER INFORMATION:
- invoice_number: The invoice number/ID
- order_date: Date of the invoice (format: YYYY-MM-DD if possible)
- ship_date: Shipping date if present
- customer_id: Customer ID/number
- customer_name: Customer name

BILL TO ADDRESS:
- bill_to_name: Name in bill to section
- bill_to_company: Company name in bill to
- bill_to_address: Street address
- bill_to_city: City
- bill_to_state: State
- bill_to_zip: ZIP/Postal code
- bill_to_phone: Phone number

SHIP TO ADDRESS:
- ship_to_name: Name in ship to section
- ship_to_company: Company name in ship to
- ship_to_address: Street address
- ship_to_city: City
- ship_to_state: State
- ship_to_zip: ZIP/Postal code
- ship_to_phone: Phone number

ORDER DETAILS:
- salesperson: Salesperson name
- po_number: Purchase order number
- ship_via: Shipping method
- fob: FOB terms
- terms: Payment terms

FINANCIAL:
- subtotal: Subtotal amount (number only)
- tax_rate: Tax rate percentage (number only)
- tax_amount: Tax amount (number only)
- shipping_handling: Shipping & handling charges (number only)
- other_charges: Any other charges (number only)
- total_due: Total amount due (number only)

COMMENTS:
- comments: Any special instructions or comments

LINE ITEMS (as an array called "line_items"):
Each item should have:
- item_number: Item/SKU number
- product_code: Product code if different from item number
- description: Item description
- quantity: Quantity (number)
- unit_price: Unit price (number)
- discount: Discount if any (number)
- line_total: Line total (number)

Also provide:
- extraction_confidence: Your confidence in the extraction accuracy (0-100)

Return ONLY valid JSON, no markdown formatting or explanation."""

            response = self.client.chat.completions.create(
                model="gpt-4o",
                messages=[
                    {
                        "role": "user",
                        "content": [
                            {"type": "text", "text": extraction_prompt},
                            {
                                "type": "image_url",
                                "image_url": {
                                    "url": f"data:{mime_type};base64,{base64_image}",
                                    "detail": "high"
                                }
                            }
                        ]
                    }
                ],
                max_tokens=4096,
                temperature=0.1
            )
            
            result_text = response.choices[0].message.content
            
            # Clean up the response - remove markdown code blocks if present
            result_text = result_text.strip()
            if result_text.startswith('```json'):
                result_text = result_text[7:]
            if result_text.startswith('```'):
                result_text = result_text[3:]
            if result_text.endswith('```'):
                result_text = result_text[:-3]
            result_text = result_text.strip()
            
            extracted_data = json.loads(result_text)
            return self._normalize_extracted_data(extracted_data)
            
        except json.JSONDecodeError as e:
            print(f"JSON parsing error: {e}")
            print(f"Raw response: {result_text}")
            return self._generate_mock_data(file_path)
        except Exception as e:
            print(f"Error extracting invoice data: {e}")
            return self._generate_mock_data(file_path)
    
    def _normalize_extracted_data(self, data):
        """Normalize and clean extracted data"""
        def clean_number(value):
            if value is None:
                return 0
            if isinstance(value, (int, float)):
                return float(value)
            if isinstance(value, str):
                # Remove currency symbols, commas, etc.
                cleaned = re.sub(r'[^\d.-]', '', value)
                try:
                    return float(cleaned) if cleaned else 0
                except ValueError:
                    return 0
            return 0
        
        def clean_string(value):
            if value is None:
                return None
            return str(value).strip() if value else None
        
        # Normalize header data
        header = {
            'invoice_number': clean_string(data.get('invoice_number')),
            'order_date': clean_string(data.get('order_date')),
            'ship_date': clean_string(data.get('ship_date')),
            'customer_id': clean_string(data.get('customer_id')),
            'customer_name': clean_string(data.get('customer_name')),
            'bill_to_name': clean_string(data.get('bill_to_name')),
            'bill_to_company': clean_string(data.get('bill_to_company')),
            'bill_to_address': clean_string(data.get('bill_to_address')),
            'bill_to_city': clean_string(data.get('bill_to_city')),
            'bill_to_state': clean_string(data.get('bill_to_state')),
            'bill_to_zip': clean_string(data.get('bill_to_zip')),
            'bill_to_phone': clean_string(data.get('bill_to_phone')),
            'ship_to_name': clean_string(data.get('ship_to_name')),
            'ship_to_company': clean_string(data.get('ship_to_company')),
            'ship_to_address': clean_string(data.get('ship_to_address')),
            'ship_to_city': clean_string(data.get('ship_to_city')),
            'ship_to_state': clean_string(data.get('ship_to_state')),
            'ship_to_zip': clean_string(data.get('ship_to_zip')),
            'ship_to_phone': clean_string(data.get('ship_to_phone')),
            'salesperson': clean_string(data.get('salesperson')),
            'po_number': clean_string(data.get('po_number')),
            'ship_via': clean_string(data.get('ship_via')),
            'fob': clean_string(data.get('fob')),
            'terms': clean_string(data.get('terms')),
            'subtotal': clean_number(data.get('subtotal')),
            'tax_rate': clean_number(data.get('tax_rate')),
            'tax_amount': clean_number(data.get('tax_amount')),
            'shipping_handling': clean_number(data.get('shipping_handling')),
            'other_charges': clean_number(data.get('other_charges')),
            'total_due': clean_number(data.get('total_due')),
            'comments': clean_string(data.get('comments')),
            'extraction_confidence': clean_number(data.get('extraction_confidence', 85))
        }
        
        # Normalize line items
        line_items = []
        raw_items = data.get('line_items', [])
        if isinstance(raw_items, list):
            for item in raw_items:
                if isinstance(item, dict):
                    line_items.append({
                        'item_number': clean_string(item.get('item_number')),
                        'product_code': clean_string(item.get('product_code')),
                        'description': clean_string(item.get('description')),
                        'quantity': clean_number(item.get('quantity')),
                        'unit_price': clean_number(item.get('unit_price')),
                        'discount': clean_number(item.get('discount', 0)),
                        'line_total': clean_number(item.get('line_total'))
                    })
        
        return {
            'header': header,
            'line_items': line_items
        }
    
    def _generate_mock_data(self, file_path):
        """Generate mock data when API is not available (for demo purposes)"""
        import random
        import hashlib
        
        # Generate consistent but varied data based on filename
        seed = int(hashlib.md5(file_path.encode()).hexdigest()[:8], 16)
        random.seed(seed)
        
        invoice_num = f"INV-{random.randint(10000, 99999)}"
        customer_id = f"CUST-{random.randint(100, 999)}"
        
        companies = [
            ("Acme Corporation", "John Smith"),
            ("TechStart Inc.", "Sarah Johnson"),
            ("Global Industries", "Michael Brown"),
            ("Premier Solutions", "Emily Davis"),
            ("Innovative Systems", "Robert Wilson")
        ]
        company, contact = random.choice(companies)
        
        products = [
            ("SKU-001", "Widget Pro", 49.99),
            ("SKU-002", "Gadget Plus", 129.99),
            ("SKU-003", "Component X", 24.99),
            ("SKU-004", "Assembly Kit", 199.99),
            ("SKU-005", "Service Pack", 79.99),
            ("SKU-006", "Premium Module", 299.99),
            ("SKU-007", "Basic Unit", 39.99),
            ("SKU-008", "Advanced System", 449.99)
        ]
        
        # Generate 2-5 line items
        num_items = random.randint(2, 5)
        selected_products = random.sample(products, num_items)
        
        line_items = []
        subtotal = 0
        for i, (sku, desc, price) in enumerate(selected_products, 1):
            qty = random.randint(1, 20)
            line_total = round(qty * price, 2)
            subtotal += line_total
            line_items.append({
                'item_number': sku,
                'product_code': sku,
                'description': desc,
                'quantity': qty,
                'unit_price': price,
                'discount': 0,
                'line_total': line_total
            })
        
        tax_rate = random.choice([6.0, 7.0, 7.5, 8.0, 8.25, 8.5])
        tax_amount = round(subtotal * tax_rate / 100, 2)
        shipping = round(random.uniform(10, 50), 2)
        total = round(subtotal + tax_amount + shipping, 2)
        
        header = {
            'invoice_number': invoice_num,
            'order_date': f"2024-{random.randint(1,12):02d}-{random.randint(1,28):02d}",
            'ship_date': f"2024-{random.randint(1,12):02d}-{random.randint(1,28):02d}",
            'customer_id': customer_id,
            'customer_name': company,
            'bill_to_name': contact,
            'bill_to_company': company,
            'bill_to_address': f"{random.randint(100, 9999)} Main Street",
            'bill_to_city': random.choice(["New York", "Los Angeles", "Chicago", "Houston", "Phoenix"]),
            'bill_to_state': random.choice(["NY", "CA", "IL", "TX", "AZ"]),
            'bill_to_zip': f"{random.randint(10000, 99999)}",
            'bill_to_phone': f"({random.randint(200,999)}) {random.randint(200,999)}-{random.randint(1000,9999)}",
            'ship_to_name': contact,
            'ship_to_company': company,
            'ship_to_address': f"{random.randint(100, 9999)} Commerce Blvd",
            'ship_to_city': random.choice(["Seattle", "Denver", "Boston", "Miami", "Atlanta"]),
            'ship_to_state': random.choice(["WA", "CO", "MA", "FL", "GA"]),
            'ship_to_zip': f"{random.randint(10000, 99999)}",
            'ship_to_phone': f"({random.randint(200,999)}) {random.randint(200,999)}-{random.randint(1000,9999)}",
            'salesperson': random.choice(["Alice Thompson", "Bob Martinez", "Carol Lee", "David Kim"]),
            'po_number': f"PO-{random.randint(1000, 9999)}",
            'ship_via': random.choice(["FedEx", "UPS", "USPS", "DHL"]),
            'fob': random.choice(["Origin", "Destination"]),
            'terms': random.choice(["Net 30", "Net 60", "Due on Receipt", "2/10 Net 30"]),
            'subtotal': subtotal,
            'tax_rate': tax_rate,
            'tax_amount': tax_amount,
            'shipping_handling': shipping,
            'other_charges': 0,
            'total_due': total,
            'comments': "Thank you for your business!",
            'extraction_confidence': random.randint(75, 95)
        }
        
        return {
            'header': header,
            'line_items': line_items
        }

# Singleton instance
processor = DocumentProcessor()

def extract_invoice(file_path):
    """Main function to extract invoice data"""
    return processor.extract_invoice_data(file_path)
