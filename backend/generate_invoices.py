"""
Generate sample invoice images for demonstration purposes.
Creates multiple invoice templates with different styles and data.
"""

from PIL import Image, ImageDraw, ImageFont
import os

# Ensure sample_invoices directory exists
INVOICE_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'sample_invoices')
os.makedirs(INVOICE_DIR, exist_ok=True)

def get_font(size, bold=False):
    """Get a font, falling back to default if custom fonts not available"""
    try:
        if bold:
            return ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", size)
        return ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", size)
    except:
        return ImageFont.load_default()

def draw_text(draw, pos, text, font, fill='black'):
    """Draw text at position"""
    draw.text(pos, str(text), font=font, fill=fill)

def draw_rect(draw, pos, fill=None, outline=None, width=1):
    """Draw rectangle"""
    draw.rectangle(pos, fill=fill, outline=outline, width=width)

def generate_invoice_1():
    """Classic Blue Header Invoice - Similar to the provided template"""
    width, height = 850, 1100
    img = Image.new('RGB', (width, height), 'white')
    draw = ImageDraw.Draw(img)
    
    # Fonts
    title_font = get_font(28, bold=True)
    header_font = get_font(14, bold=True)
    normal_font = get_font(11)
    small_font = get_font(10)
    
    # Colors
    blue = '#1a237e'
    light_blue = '#e8eaf6'
    
    # Company Header
    draw_text(draw, (50, 40), "TechCorp Solutions", title_font, blue)
    draw_text(draw, (50, 80), "123 Technology Drive", normal_font)
    draw_text(draw, (50, 95), "San Francisco, CA 94102", normal_font)
    draw_text(draw, (50, 110), "Phone: (415) 555-0100", normal_font)
    draw_text(draw, (50, 125), "Fax: (415) 555-0101", normal_font)
    draw_text(draw, (50, 140), "www.techcorpsolutions.com", normal_font)
    
    # Invoice Title
    draw_text(draw, (650, 40), "INVOICE", get_font(36, bold=True), blue)
    
    # Invoice Details Box
    draw_rect(draw, (550, 90, 800, 170), outline=blue, width=2)
    draw_text(draw, (560, 95), "DATE:", header_font)
    draw_text(draw, (680, 95), "01/15/2024", normal_font)
    draw_text(draw, (560, 115), "INVOICE #:", header_font)
    draw_text(draw, (680, 115), "INV-2024-001", normal_font)
    draw_text(draw, (560, 135), "CUSTOMER ID:", header_font)
    draw_text(draw, (680, 135), "CUST-1001", normal_font)
    
    # Bill To / Ship To Section
    y_pos = 200
    draw_rect(draw, (50, y_pos, 400, y_pos + 25), fill=blue)
    draw_text(draw, (60, y_pos + 5), "BILL TO:", get_font(12, bold=True), 'white')
    
    draw_rect(draw, (420, y_pos, 800, y_pos + 25), fill=blue)
    draw_text(draw, (430, y_pos + 5), "SHIP TO:", get_font(12, bold=True), 'white')
    
    # Bill To Details
    draw_rect(draw, (50, y_pos + 25, 400, y_pos + 120), outline='gray')
    draw_text(draw, (60, y_pos + 35), "Acme Corporation", normal_font)
    draw_text(draw, (60, y_pos + 50), "Attn: John Smith", normal_font)
    draw_text(draw, (60, y_pos + 65), "456 Business Ave, Suite 200", normal_font)
    draw_text(draw, (60, y_pos + 80), "New York, NY 10001", normal_font)
    draw_text(draw, (60, y_pos + 95), "Phone: (212) 555-0200", normal_font)
    
    # Ship To Details
    draw_rect(draw, (420, y_pos + 25, 800, y_pos + 120), outline='gray')
    draw_text(draw, (430, y_pos + 35), "Acme Corporation - Warehouse", normal_font)
    draw_text(draw, (430, y_pos + 50), "Attn: Receiving Dept", normal_font)
    draw_text(draw, (430, y_pos + 65), "789 Industrial Blvd", normal_font)
    draw_text(draw, (430, y_pos + 80), "Newark, NJ 07102", normal_font)
    draw_text(draw, (430, y_pos + 95), "Phone: (973) 555-0300", normal_font)
    
    # Order Info Row
    y_pos = 350
    headers = ["SALESPERSON", "P.O. #", "SHIP DATE", "SHIP VIA", "F.O.B.", "TERMS"]
    col_widths = [130, 100, 100, 120, 100, 150]
    x = 50
    
    for i, header in enumerate(headers):
        draw_rect(draw, (x, y_pos, x + col_widths[i], y_pos + 25), fill=blue)
        draw_text(draw, (x + 5, y_pos + 5), header, get_font(10, bold=True), 'white')
        x += col_widths[i]
    
    # Order Info Values
    values = ["Mike Johnson", "PO-45678", "01/18/2024", "FedEx Ground", "Destination", "Net 30"]
    x = 50
    for i, value in enumerate(values):
        draw_rect(draw, (x, y_pos + 25, x + col_widths[i], y_pos + 50), outline='gray')
        draw_text(draw, (x + 5, y_pos + 32), value, normal_font)
        x += col_widths[i]
    
    # Line Items Header
    y_pos = 420
    item_headers = ["ITEM #", "DESCRIPTION", "QTY", "UNIT PRICE", "TOTAL"]
    item_widths = [100, 350, 80, 100, 120]
    x = 50
    
    for i, header in enumerate(item_headers):
        draw_rect(draw, (x, y_pos, x + item_widths[i], y_pos + 25), fill=blue)
        draw_text(draw, (x + 5, y_pos + 5), header, get_font(10, bold=True), 'white')
        x += item_widths[i]
    
    # Line Items
    items = [
        ("SKU-10001", "Enterprise Software License - Annual", 5, 1200.00, 6000.00),
        ("SKU-10002", "Technical Support Package - Premium", 5, 300.00, 1500.00),
        ("SKU-10003", "Cloud Storage - 1TB Annual", 10, 99.99, 999.90),
        ("SKU-10004", "Training Session - On-site (per day)", 2, 1500.00, 3000.00),
        ("SKU-10005", "Implementation Services", 1, 2500.00, 2500.00),
    ]
    
    y_pos += 25
    for item in items:
        x = 50
        draw_rect(draw, (x, y_pos, x + item_widths[0], y_pos + 25), outline='lightgray')
        draw_text(draw, (x + 5, y_pos + 5), item[0], normal_font)
        x += item_widths[0]
        
        draw_rect(draw, (x, y_pos, x + item_widths[1], y_pos + 25), outline='lightgray')
        draw_text(draw, (x + 5, y_pos + 5), item[1], normal_font)
        x += item_widths[1]
        
        draw_rect(draw, (x, y_pos, x + item_widths[2], y_pos + 25), outline='lightgray')
        draw_text(draw, (x + 5, y_pos + 5), str(item[2]), normal_font)
        x += item_widths[2]
        
        draw_rect(draw, (x, y_pos, x + item_widths[3], y_pos + 25), outline='lightgray')
        draw_text(draw, (x + 5, y_pos + 5), f"${item[3]:,.2f}", normal_font)
        x += item_widths[3]
        
        draw_rect(draw, (x, y_pos, x + item_widths[4], y_pos + 25), outline='lightgray')
        draw_text(draw, (x + 5, y_pos + 5), f"${item[4]:,.2f}", normal_font)
        
        y_pos += 25
    
    # Totals Section
    y_pos = 700
    draw_text(draw, (550, y_pos), "SUBTOTAL:", header_font)
    draw_text(draw, (700, y_pos), "$13,999.90", normal_font)
    
    draw_text(draw, (550, y_pos + 25), "TAX RATE:", header_font)
    draw_text(draw, (700, y_pos + 25), "8.875%", normal_font)
    
    draw_text(draw, (550, y_pos + 50), "TAX:", header_font)
    draw_text(draw, (700, y_pos + 50), "$1,242.49", normal_font)
    
    draw_text(draw, (550, y_pos + 75), "S & H:", header_font)
    draw_text(draw, (700, y_pos + 75), "$75.00", normal_font)
    
    draw_rect(draw, (545, y_pos + 100, 800, y_pos + 130), fill=light_blue, outline=blue)
    draw_text(draw, (550, y_pos + 105), "TOTAL:", get_font(14, bold=True), blue)
    draw_text(draw, (680, y_pos + 105), "$15,317.39", get_font(14, bold=True), blue)
    
    # Comments Section
    y_pos = 700
    draw_rect(draw, (50, y_pos, 500, y_pos + 25), fill=light_blue)
    draw_text(draw, (60, y_pos + 5), "Other Comments or Special Instructions", get_font(11, bold=True), blue)
    draw_rect(draw, (50, y_pos + 25, 500, y_pos + 100), outline='gray')
    draw_text(draw, (60, y_pos + 35), "1. Payment due within 30 days of invoice date.", small_font)
    draw_text(draw, (60, y_pos + 50), "2. Please reference invoice number on payment.", small_font)
    draw_text(draw, (60, y_pos + 65), "3. Contact support@techcorpsolutions.com for questions.", small_font)
    
    # Footer
    draw_text(draw, (250, 1000), "Make all checks payable to TechCorp Solutions", normal_font)
    draw_text(draw, (200, 1030), "If you have questions, contact: billing@techcorpsolutions.com", small_font)
    draw_text(draw, (300, 1060), "Thank You For Your Business!", get_font(14, bold=True), blue)
    
    # Save
    img.save(os.path.join(INVOICE_DIR, 'invoice_classic_blue.png'), 'PNG')
    print("Generated: invoice_classic_blue.png")

def generate_invoice_2():
    """Modern Minimalist Invoice"""
    width, height = 850, 1100
    img = Image.new('RGB', (width, height), 'white')
    draw = ImageDraw.Draw(img)
    
    # Fonts
    title_font = get_font(32, bold=True)
    header_font = get_font(12, bold=True)
    normal_font = get_font(11)
    small_font = get_font(10)
    
    # Colors
    dark = '#2c3e50'
    accent = '#3498db'
    light_gray = '#ecf0f1'
    
    # Header Line
    draw_rect(draw, (0, 0, width, 8), fill=accent)
    
    # Company Info (Left)
    draw_text(draw, (50, 40), "INNOVATE", title_font, dark)
    draw_text(draw, (50, 80), "DIGITAL SOLUTIONS", get_font(14), dark)
    draw_text(draw, (50, 110), "500 Innovation Way", normal_font, 'gray')
    draw_text(draw, (50, 125), "Austin, TX 78701", normal_font, 'gray')
    draw_text(draw, (50, 140), "hello@innovatedigital.com", normal_font, accent)
    
    # Invoice Info (Right)
    draw_text(draw, (600, 40), "INVOICE", get_font(24, bold=True), dark)
    draw_text(draw, (600, 80), "Invoice Number:", small_font, 'gray')
    draw_text(draw, (720, 80), "INV-2024-0042", header_font, dark)
    draw_text(draw, (600, 100), "Issue Date:", small_font, 'gray')
    draw_text(draw, (720, 100), "January 20, 2024", normal_font, dark)
    draw_text(draw, (600, 120), "Due Date:", small_font, 'gray')
    draw_text(draw, (720, 120), "February 19, 2024", normal_font, dark)
    
    # Divider
    draw_rect(draw, (50, 180, 800, 181), fill=light_gray)
    
    # Bill To
    draw_text(draw, (50, 200), "BILL TO", header_font, accent)
    draw_text(draw, (50, 225), "Global Enterprises Inc.", get_font(12, bold=True), dark)
    draw_text(draw, (50, 245), "Sarah Williams, CFO", normal_font, dark)
    draw_text(draw, (50, 260), "1200 Corporate Center", normal_font, 'gray')
    draw_text(draw, (50, 275), "Chicago, IL 60601", normal_font, 'gray')
    draw_text(draw, (50, 290), "Customer ID: GE-2024-001", small_font, 'gray')
    
    # Ship To
    draw_text(draw, (450, 200), "SHIP TO", header_font, accent)
    draw_text(draw, (450, 225), "Global Enterprises Inc.", get_font(12, bold=True), dark)
    draw_text(draw, (450, 245), "IT Department", normal_font, dark)
    draw_text(draw, (450, 260), "1200 Corporate Center, Floor 5", normal_font, 'gray')
    draw_text(draw, (450, 275), "Chicago, IL 60601", normal_font, 'gray')
    
    # Line Items Header
    y_pos = 350
    draw_rect(draw, (50, y_pos, 800, y_pos + 35), fill=light_gray)
    draw_text(draw, (60, y_pos + 10), "DESCRIPTION", header_font, dark)
    draw_text(draw, (450, y_pos + 10), "QTY", header_font, dark)
    draw_text(draw, (530, y_pos + 10), "RATE", header_font, dark)
    draw_text(draw, (650, y_pos + 10), "AMOUNT", header_font, dark)
    
    # Line Items
    items = [
        ("Website Redesign - UX/UI Design", "Complete redesign of corporate website", 1, 8500.00),
        ("Mobile App Development", "iOS and Android native applications", 1, 25000.00),
        ("API Integration Services", "Third-party API integrations", 40, 150.00),
        ("Cloud Infrastructure Setup", "AWS deployment and configuration", 1, 3500.00),
        ("Monthly Maintenance (3 months)", "Ongoing support and updates", 3, 1200.00),
    ]
    
    y_pos += 35
    for item in items:
        draw_text(draw, (60, y_pos + 10), item[0], normal_font, dark)
        draw_text(draw, (60, y_pos + 25), item[1], small_font, 'gray')
        draw_text(draw, (450, y_pos + 15), str(item[2]), normal_font, dark)
        draw_text(draw, (530, y_pos + 15), f"${item[3]:,.2f}", normal_font, dark)
        total = item[2] * item[3]
        draw_text(draw, (650, y_pos + 15), f"${total:,.2f}", normal_font, dark)
        draw_rect(draw, (50, y_pos + 45, 800, y_pos + 46), fill=light_gray)
        y_pos += 50
    
    # Totals
    y_pos = 650
    draw_text(draw, (550, y_pos), "Subtotal:", normal_font, 'gray')
    draw_text(draw, (700, y_pos), "$46,100.00", normal_font, dark)
    
    draw_text(draw, (550, y_pos + 25), "Tax (8.25%):", normal_font, 'gray')
    draw_text(draw, (700, y_pos + 25), "$3,803.25", normal_font, dark)
    
    draw_text(draw, (550, y_pos + 50), "Shipping:", normal_font, 'gray')
    draw_text(draw, (700, y_pos + 50), "$0.00", normal_font, dark)
    
    draw_rect(draw, (545, y_pos + 75, 800, y_pos + 110), fill=accent)
    draw_text(draw, (555, y_pos + 85), "TOTAL DUE:", get_font(12, bold=True), 'white')
    draw_text(draw, (680, y_pos + 85), "$49,903.25", get_font(14, bold=True), 'white')
    
    # Payment Info
    y_pos = 800
    draw_text(draw, (50, y_pos), "PAYMENT INFORMATION", header_font, accent)
    draw_text(draw, (50, y_pos + 25), "Bank: First National Bank", normal_font, dark)
    draw_text(draw, (50, y_pos + 40), "Account: 1234567890", normal_font, dark)
    draw_text(draw, (50, y_pos + 55), "Routing: 021000021", normal_font, dark)
    
    # Notes
    draw_text(draw, (400, y_pos), "NOTES", header_font, accent)
    draw_text(draw, (400, y_pos + 25), "Payment is due within 30 days.", normal_font, 'gray')
    draw_text(draw, (400, y_pos + 40), "Please include invoice number with payment.", normal_font, 'gray')
    draw_text(draw, (400, y_pos + 55), "Late payments subject to 1.5% monthly fee.", normal_font, 'gray')
    
    # Footer
    draw_rect(draw, (0, 1050, width, 1100), fill=dark)
    draw_text(draw, (300, 1065), "Thank you for your business!", get_font(12), 'white')
    
    img.save(os.path.join(INVOICE_DIR, 'invoice_modern_minimal.png'), 'PNG')
    print("Generated: invoice_modern_minimal.png")

def generate_invoice_3():
    """Professional Services Invoice - Green Theme"""
    width, height = 850, 1100
    img = Image.new('RGB', (width, height), 'white')
    draw = ImageDraw.Draw(img)
    
    # Fonts
    title_font = get_font(28, bold=True)
    header_font = get_font(12, bold=True)
    normal_font = get_font(11)
    small_font = get_font(10)
    
    # Colors
    green = '#27ae60'
    dark_green = '#1e8449'
    light_green = '#e8f8f5'
    dark = '#2c3e50'
    
    # Header Background
    draw_rect(draw, (0, 0, width, 150), fill=green)
    
    # Company Name
    draw_text(draw, (50, 30), "GREENLEAF", get_font(36, bold=True), 'white')
    draw_text(draw, (50, 75), "CONSULTING GROUP", get_font(18), 'white')
    draw_text(draw, (50, 105), "Professional Business Solutions", small_font, light_green)
    
    # Invoice Badge
    draw_rect(draw, (600, 30, 800, 120), fill='white', outline=None)
    draw_text(draw, (620, 40), "INVOICE", get_font(20, bold=True), green)
    draw_text(draw, (620, 70), "#GLC-2024-0089", header_font, dark)
    draw_text(draw, (620, 90), "Date: 01/22/2024", small_font, 'gray')
    
    # Contact Info Bar
    draw_rect(draw, (0, 150, width, 180), fill=dark_green)
    draw_text(draw, (50, 158), "📍 750 Green Street, Portland, OR 97201", small_font, 'white')
    draw_text(draw, (350, 158), "📞 (503) 555-0150", small_font, 'white')
    draw_text(draw, (550, 158), "✉ info@greenleafconsulting.com", small_font, 'white')
    
    # Client Info Section
    y_pos = 210
    draw_rect(draw, (50, y_pos, 380, y_pos + 130), fill=light_green)
    draw_text(draw, (60, y_pos + 10), "CLIENT INFORMATION", header_font, green)
    draw_text(draw, (60, y_pos + 35), "Pacific Northwest Industries", get_font(12, bold=True), dark)
    draw_text(draw, (60, y_pos + 55), "Robert Chen, Operations Director", normal_font, dark)
    draw_text(draw, (60, y_pos + 75), "2500 Harbor Drive", normal_font, 'gray')
    draw_text(draw, (60, y_pos + 90), "Seattle, WA 98101", normal_font, 'gray')
    draw_text(draw, (60, y_pos + 105), "Client ID: PNI-2023-045", small_font, 'gray')
    
    # Project Info
    draw_rect(draw, (420, y_pos, 800, y_pos + 130), fill=light_green)
    draw_text(draw, (430, y_pos + 10), "PROJECT DETAILS", header_font, green)
    draw_text(draw, (430, y_pos + 35), "Project: Strategic Planning 2024", normal_font, dark)
    draw_text(draw, (430, y_pos + 55), "PO Number: PNI-PO-2024-012", normal_font, dark)
    draw_text(draw, (430, y_pos + 75), "Project Manager: Lisa Anderson", normal_font, dark)
    draw_text(draw, (430, y_pos + 95), "Terms: Net 45", normal_font, dark)
    
    # Services Table Header
    y_pos = 370
    draw_rect(draw, (50, y_pos, 800, y_pos + 35), fill=green)
    draw_text(draw, (60, y_pos + 10), "SERVICE", get_font(11, bold=True), 'white')
    draw_text(draw, (400, y_pos + 10), "HOURS", get_font(11, bold=True), 'white')
    draw_text(draw, (500, y_pos + 10), "RATE", get_font(11, bold=True), 'white')
    draw_text(draw, (620, y_pos + 10), "AMOUNT", get_font(11, bold=True), 'white')
    
    # Services
    services = [
        ("Strategic Planning Workshop", "Full-day executive workshop", 8, 350.00),
        ("Market Analysis Report", "Comprehensive market research", 24, 275.00),
        ("Financial Modeling", "5-year projection models", 16, 325.00),
        ("Stakeholder Interviews", "Key personnel interviews", 12, 250.00),
        ("Final Presentation & Report", "Executive summary and recommendations", 20, 300.00),
    ]
    
    y_pos += 35
    for i, service in enumerate(services):
        bg_color = light_green if i % 2 == 0 else 'white'
        draw_rect(draw, (50, y_pos, 800, y_pos + 50), fill=bg_color)
        draw_text(draw, (60, y_pos + 10), service[0], normal_font, dark)
        draw_text(draw, (60, y_pos + 28), service[1], small_font, 'gray')
        draw_text(draw, (400, y_pos + 15), str(service[2]), normal_font, dark)
        draw_text(draw, (500, y_pos + 15), f"${service[3]:,.2f}/hr", normal_font, dark)
        total = service[2] * service[3]
        draw_text(draw, (620, y_pos + 15), f"${total:,.2f}", normal_font, dark)
        y_pos += 50
    
    # Totals Section
    y_pos = 660
    draw_rect(draw, (500, y_pos, 800, y_pos + 150), fill=light_green)
    
    draw_text(draw, (520, y_pos + 15), "Subtotal:", normal_font, dark)
    draw_text(draw, (700, y_pos + 15), "$23,700.00", normal_font, dark)
    
    draw_text(draw, (520, y_pos + 40), "Discount (10%):", normal_font, dark)
    draw_text(draw, (700, y_pos + 40), "-$2,370.00", normal_font, green)
    
    draw_text(draw, (520, y_pos + 65), "Tax (0%):", normal_font, dark)
    draw_text(draw, (700, y_pos + 65), "$0.00", normal_font, dark)
    
    draw_rect(draw, (510, y_pos + 90, 790, y_pos + 140), fill=green)
    draw_text(draw, (520, y_pos + 105), "TOTAL DUE:", get_font(14, bold=True), 'white')
    draw_text(draw, (670, y_pos + 105), "$21,330.00", get_font(16, bold=True), 'white')
    
    # Notes Section
    y_pos = 660
    draw_text(draw, (50, y_pos), "TERMS & CONDITIONS", header_font, green)
    draw_text(draw, (50, y_pos + 25), "• Payment due within 45 days of invoice date", small_font, 'gray')
    draw_text(draw, (50, y_pos + 40), "• Wire transfer or check accepted", small_font, 'gray')
    draw_text(draw, (50, y_pos + 55), "• Questions? Contact accounting@greenleafconsulting.com", small_font, 'gray')
    draw_text(draw, (50, y_pos + 70), "• Project deliverables available in client portal", small_font, 'gray')
    
    # Footer
    draw_rect(draw, (0, 1020, width, 1100), fill=green)
    draw_text(draw, (250, 1040), "Growing Your Business, Sustainably", get_font(14, bold=True), 'white')
    draw_text(draw, (280, 1065), "www.greenleafconsulting.com", normal_font, light_green)
    
    img.save(os.path.join(INVOICE_DIR, 'invoice_professional_green.png'), 'PNG')
    print("Generated: invoice_professional_green.png")

def generate_invoice_4():
    """Retail/Product Invoice - Orange Theme"""
    width, height = 850, 1100
    img = Image.new('RGB', (width, height), 'white')
    draw = ImageDraw.Draw(img)
    
    # Fonts
    title_font = get_font(28, bold=True)
    header_font = get_font(12, bold=True)
    normal_font = get_font(11)
    small_font = get_font(10)
    
    # Colors
    orange = '#e67e22'
    dark_orange = '#d35400'
    light_orange = '#fef5e7'
    dark = '#2c3e50'
    
    # Header
    draw_rect(draw, (0, 0, 300, 120), fill=orange)
    draw_text(draw, (20, 25), "SUPPLY", get_font(32, bold=True), 'white')
    draw_text(draw, (20, 65), "DEPOT", get_font(32, bold=True), 'white')
    draw_text(draw, (20, 100), "Industrial Supplies", small_font, light_orange)
    
    # Invoice Title
    draw_text(draw, (550, 30), "SALES INVOICE", get_font(24, bold=True), orange)
    
    # Invoice Details
    draw_rect(draw, (500, 60, 800, 150), outline=orange, width=2)
    details = [
        ("Invoice #:", "SD-INV-2024-156"),
        ("Date:", "01/25/2024"),
        ("Due Date:", "02/24/2024"),
        ("Customer ID:", "CUST-5567"),
    ]
    y = 70
    for label, value in details:
        draw_text(draw, (510, y), label, small_font, 'gray')
        draw_text(draw, (620, y), value, normal_font, dark)
        y += 20
    
    # Company Contact
    draw_text(draw, (320, 30), "1000 Industrial Park", small_font, 'gray')
    draw_text(draw, (320, 45), "Houston, TX 77001", small_font, 'gray')
    draw_text(draw, (320, 60), "Tel: (713) 555-0175", small_font, 'gray')
    draw_text(draw, (320, 75), "orders@supplydepot.com", small_font, orange)
    
    # Billing Section
    y_pos = 180
    
    # Bill To
    draw_rect(draw, (50, y_pos, 380, y_pos + 25), fill=orange)
    draw_text(draw, (60, y_pos + 5), "BILL TO", get_font(11, bold=True), 'white')
    draw_rect(draw, (50, y_pos + 25, 380, y_pos + 110), outline='lightgray')
    draw_text(draw, (60, y_pos + 35), "Construction Plus LLC", get_font(11, bold=True), dark)
    draw_text(draw, (60, y_pos + 52), "James Martinez", normal_font, dark)
    draw_text(draw, (60, y_pos + 67), "4500 Builder's Way", normal_font, 'gray')
    draw_text(draw, (60, y_pos + 82), "Dallas, TX 75201", normal_font, 'gray')
    
    # Ship To
    draw_rect(draw, (420, y_pos, 800, y_pos + 25), fill=orange)
    draw_text(draw, (430, y_pos + 5), "SHIP TO", get_font(11, bold=True), 'white')
    draw_rect(draw, (420, y_pos + 25, 800, y_pos + 110), outline='lightgray')
    draw_text(draw, (430, y_pos + 35), "Construction Plus LLC - Site #3", get_font(11, bold=True), dark)
    draw_text(draw, (430, y_pos + 52), "Attn: Site Manager", normal_font, dark)
    draw_text(draw, (430, y_pos + 67), "8900 Project Road", normal_font, 'gray')
    draw_text(draw, (430, y_pos + 82), "Fort Worth, TX 76102", normal_font, 'gray')
    
    # Order Info
    y_pos = 310
    order_info = [
        ("P.O. Number:", "CP-PO-2024-089"),
        ("Sales Rep:", "Tom Wilson"),
        ("Ship Via:", "Freight Truck"),
        ("Terms:", "Net 30"),
    ]
    x = 50
    for label, value in order_info:
        draw_text(draw, (x, y_pos), label, small_font, 'gray')
        draw_text(draw, (x, y_pos + 15), value, normal_font, dark)
        x += 190
    
    # Products Table
    y_pos = 360
    draw_rect(draw, (50, y_pos, 800, y_pos + 30), fill=orange)
    headers = [("SKU", 60), ("PRODUCT", 150), ("QTY", 420), ("UNIT", 490), ("PRICE", 570), ("TOTAL", 680)]
    for header, x in headers:
        draw_text(draw, (x, y_pos + 8), header, get_font(10, bold=True), 'white')
    
    products = [
        ("SD-1001", "Steel Beam 8ft x 4in", 50, "EA", 89.99, 4499.50),
        ("SD-1002", "Concrete Mix 80lb Bag", 200, "BAG", 6.99, 1398.00),
        ("SD-1003", "Rebar #4 20ft", 100, "EA", 12.50, 1250.00),
        ("SD-1004", "Safety Helmet - Yellow", 25, "EA", 24.99, 624.75),
        ("SD-1005", "Work Gloves - Large", 50, "PAIR", 8.99, 449.50),
        ("SD-1006", "Lumber 2x4x8", 150, "EA", 5.49, 823.50),
        ("SD-1007", "Plywood 4x8 3/4in", 40, "SHEET", 45.99, 1839.60),
    ]
    
    y_pos += 30
    for i, product in enumerate(products):
        bg = light_orange if i % 2 == 0 else 'white'
        draw_rect(draw, (50, y_pos, 800, y_pos + 28), fill=bg)
        draw_text(draw, (60, y_pos + 7), product[0], small_font, dark)
        draw_text(draw, (150, y_pos + 7), product[1], normal_font, dark)
        draw_text(draw, (420, y_pos + 7), str(product[2]), normal_font, dark)
        draw_text(draw, (490, y_pos + 7), product[3], small_font, 'gray')
        draw_text(draw, (570, y_pos + 7), f"${product[4]:,.2f}", normal_font, dark)
        draw_text(draw, (680, y_pos + 7), f"${product[5]:,.2f}", normal_font, dark)
        y_pos += 28
    
    # Totals
    y_pos = 620
    draw_rect(draw, (500, y_pos, 800, y_pos + 160), fill=light_orange, outline=orange)
    
    totals = [
        ("Subtotal:", "$10,884.85"),
        ("Shipping:", "$350.00"),
        ("Tax (8.25%):", "$897.99"),
    ]
    ty = y_pos + 15
    for label, value in totals:
        draw_text(draw, (520, ty), label, normal_font, dark)
        draw_text(draw, (700, ty), value, normal_font, dark)
        ty += 25
    
    draw_rect(draw, (510, y_pos + 100, 790, y_pos + 150), fill=orange)
    draw_text(draw, (520, y_pos + 115), "AMOUNT DUE:", get_font(14, bold=True), 'white')
    draw_text(draw, (670, y_pos + 115), "$12,132.84", get_font(16, bold=True), 'white')
    
    # Notes
    y_pos = 620
    draw_text(draw, (50, y_pos), "NOTES:", header_font, orange)
    draw_text(draw, (50, y_pos + 20), "• Delivery scheduled for 01/28/2024", small_font, 'gray')
    draw_text(draw, (50, y_pos + 35), "• Please have forklift available for unloading", small_font, 'gray')
    draw_text(draw, (50, y_pos + 50), "• Sign delivery receipt upon arrival", small_font, 'gray')
    draw_text(draw, (50, y_pos + 65), "• Returns accepted within 30 days with receipt", small_font, 'gray')
    
    # Footer
    draw_rect(draw, (0, 1020, width, 1100), fill=dark_orange)
    draw_text(draw, (200, 1035), "Your Trusted Partner in Industrial Supplies", get_font(12, bold=True), 'white')
    draw_text(draw, (280, 1060), "www.supplydepot.com | 1-800-SUPPLY", normal_font, light_orange)
    
    img.save(os.path.join(INVOICE_DIR, 'invoice_retail_orange.png'), 'PNG')
    print("Generated: invoice_retail_orange.png")

def generate_invoice_5():
    """Medical/Healthcare Invoice - Purple Theme"""
    width, height = 850, 1100
    img = Image.new('RGB', (width, height), 'white')
    draw = ImageDraw.Draw(img)
    
    # Fonts
    title_font = get_font(24, bold=True)
    header_font = get_font(12, bold=True)
    normal_font = get_font(11)
    small_font = get_font(10)
    
    # Colors
    purple = '#8e44ad'
    dark_purple = '#6c3483'
    light_purple = '#f5eef8'
    dark = '#2c3e50'
    
    # Header
    draw_rect(draw, (0, 0, width, 100), fill=purple)
    draw_text(draw, (50, 25), "MEDTECH SUPPLIES", get_font(28, bold=True), 'white')
    draw_text(draw, (50, 60), "Quality Medical Equipment & Supplies", normal_font, light_purple)
    
    # Invoice Number Box
    draw_rect(draw, (600, 20, 800, 80), fill='white')
    draw_text(draw, (620, 30), "INVOICE", get_font(16, bold=True), purple)
    draw_text(draw, (620, 55), "#MTS-2024-0234", header_font, dark)
    
    # Contact Bar
    draw_rect(draw, (0, 100, width, 130), fill=dark_purple)
    draw_text(draw, (50, 108), "📍 200 Medical Center Dr, Boston, MA 02115", small_font, 'white')
    draw_text(draw, (400, 108), "📞 (617) 555-0200", small_font, 'white')
    draw_text(draw, (580, 108), "✉ orders@medtechsupplies.com", small_font, 'white')
    
    # Invoice Details
    y_pos = 150
    draw_text(draw, (50, y_pos), "Invoice Date:", small_font, 'gray')
    draw_text(draw, (150, y_pos), "January 28, 2024", normal_font, dark)
    draw_text(draw, (300, y_pos), "Due Date:", small_font, 'gray')
    draw_text(draw, (380, y_pos), "February 27, 2024", normal_font, dark)
    draw_text(draw, (550, y_pos), "PO Number:", small_font, 'gray')
    draw_text(draw, (640, y_pos), "HC-PO-2024-567", normal_font, dark)
    
    # Customer Info
    y_pos = 190
    draw_rect(draw, (50, y_pos, 400, y_pos + 120), fill=light_purple)
    draw_text(draw, (60, y_pos + 10), "CUSTOMER", header_font, purple)
    draw_text(draw, (60, y_pos + 35), "City General Hospital", get_font(12, bold=True), dark)
    draw_text(draw, (60, y_pos + 55), "Purchasing Department", normal_font, dark)
    draw_text(draw, (60, y_pos + 70), "500 Hospital Way", normal_font, 'gray')
    draw_text(draw, (60, y_pos + 85), "Philadelphia, PA 19104", normal_font, 'gray')
    draw_text(draw, (60, y_pos + 100), "Account #: CGH-2020-001", small_font, 'gray')
    
    # Shipping Info
    draw_rect(draw, (450, y_pos, 800, y_pos + 120), fill=light_purple)
    draw_text(draw, (460, y_pos + 10), "SHIP TO", header_font, purple)
    draw_text(draw, (460, y_pos + 35), "City General Hospital", get_font(12, bold=True), dark)
    draw_text(draw, (460, y_pos + 55), "Central Supply Room", normal_font, dark)
    draw_text(draw, (460, y_pos + 70), "500 Hospital Way, Dock B", normal_font, 'gray')
    draw_text(draw, (460, y_pos + 85), "Philadelphia, PA 19104", normal_font, 'gray')
    
    # Products Table
    y_pos = 340
    draw_rect(draw, (50, y_pos, 800, y_pos + 30), fill=purple)
    cols = [("ITEM #", 60), ("DESCRIPTION", 150), ("QTY", 450), ("UNIT PRICE", 530), ("TOTAL", 680)]
    for col, x in cols:
        draw_text(draw, (x, y_pos + 8), col, get_font(10, bold=True), 'white')
    
    items = [
        ("MTS-5001", "Surgical Gloves - Sterile (Box of 100)", 50, 18.99),
        ("MTS-5002", "Disposable Face Masks N95 (Box of 50)", 100, 45.00),
        ("MTS-5003", "IV Catheter 20G (Box of 50)", 30, 65.00),
        ("MTS-5004", "Bandage Gauze 4x4 (Pack of 200)", 25, 28.50),
        ("MTS-5005", "Antiseptic Solution 1L", 40, 12.99),
        ("MTS-5006", "Syringe 10ml (Box of 100)", 20, 35.00),
    ]
    
    y_pos += 30
    for i, item in enumerate(items):
        bg = light_purple if i % 2 == 0 else 'white'
        draw_rect(draw, (50, y_pos, 800, y_pos + 35), fill=bg)
        draw_text(draw, (60, y_pos + 10), item[0], small_font, dark)
        draw_text(draw, (150, y_pos + 10), item[1], normal_font, dark)
        draw_text(draw, (450, y_pos + 10), str(item[2]), normal_font, dark)
        draw_text(draw, (530, y_pos + 10), f"${item[3]:,.2f}", normal_font, dark)
        total = item[2] * item[3]
        draw_text(draw, (680, y_pos + 10), f"${total:,.2f}", normal_font, dark)
        y_pos += 35
    
    # Totals
    y_pos = 580
    draw_rect(draw, (500, y_pos, 800, y_pos + 150), fill=light_purple, outline=purple)
    
    subtotal = sum(item[2] * item[3] for item in items)
    tax = subtotal * 0.06
    shipping = 125.00
    total = subtotal + tax + shipping
    
    draw_text(draw, (520, y_pos + 20), "Subtotal:", normal_font, dark)
    draw_text(draw, (700, y_pos + 20), f"${subtotal:,.2f}", normal_font, dark)
    
    draw_text(draw, (520, y_pos + 45), "Tax (6%):", normal_font, dark)
    draw_text(draw, (700, y_pos + 45), f"${tax:,.2f}", normal_font, dark)
    
    draw_text(draw, (520, y_pos + 70), "Shipping:", normal_font, dark)
    draw_text(draw, (700, y_pos + 70), f"${shipping:,.2f}", normal_font, dark)
    
    draw_rect(draw, (510, y_pos + 95, 790, y_pos + 140), fill=purple)
    draw_text(draw, (520, y_pos + 108), "TOTAL:", get_font(14, bold=True), 'white')
    draw_text(draw, (670, y_pos + 108), f"${total:,.2f}", get_font(16, bold=True), 'white')
    
    # Terms
    y_pos = 580
    draw_text(draw, (50, y_pos), "TERMS & CONDITIONS", header_font, purple)
    terms = [
        "• Net 30 payment terms",
        "• All products FDA approved",
        "• Temperature-controlled shipping included",
        "• Returns within 14 days for unopened items",
        "• Contact for bulk order discounts",
    ]
    ty = y_pos + 25
    for term in terms:
        draw_text(draw, (50, ty), term, small_font, 'gray')
        ty += 18
    
    # Footer
    draw_rect(draw, (0, 1020, width, 1100), fill=purple)
    draw_text(draw, (250, 1035), "Trusted by Healthcare Professionals Since 1995", get_font(12, bold=True), 'white')
    draw_text(draw, (300, 1060), "www.medtechsupplies.com", normal_font, light_purple)
    
    img.save(os.path.join(INVOICE_DIR, 'invoice_medical_purple.png'), 'PNG')
    print("Generated: invoice_medical_purple.png")

if __name__ == '__main__':
    print("Generating sample invoices...")
    generate_invoice_1()
    generate_invoice_2()
    generate_invoice_3()
    generate_invoice_4()
    generate_invoice_5()
    print(f"\nAll invoices generated in: {INVOICE_DIR}")
