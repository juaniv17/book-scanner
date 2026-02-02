from flask import Flask, render_template, request, jsonify, send_file
import csv
import os
from datetime import datetime
import requests
from flask_cors import CORS

app = Flask(__name__)
CORS(app)

# Configuration
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
CSV_FILE = os.path.join(BASE_DIR, "scanned_books.csv")

# Initialize CSV file
def setup_csv():
    if not os.path.exists(CSV_FILE):
        with open(CSV_FILE, mode="w", newline="", encoding="utf-8") as f:
            writer = csv.writer(f)
            writer.writerow(["isbn", "title", "authors", "timestamp"])

setup_csv()

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/api/scan', methods=['POST'])
def scan_barcode():
    """Process a scanned barcode"""
    data = request.get_json()
    isbn = data.get('isbn', '').strip()
    
    if not isbn:
        return jsonify({'error': 'No ISBN provided'}), 400
    
    # Check if already scanned
    is_duplicate = check_duplicate(isbn)
    
    if is_duplicate:
        return jsonify({
            'success': True,
            'duplicate': True,
            'message': 'This book has already been scanned',
            'isbn': isbn
        })
    
    # Look up book information
    book_info = get_book_info(isbn)
    
    # Save to CSV
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    with open(CSV_FILE, mode="a", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow([isbn, book_info["title"], book_info["authors"], timestamp])
    
    return jsonify({
        'success': True,
        'duplicate': False,
        'isbn': isbn,
        'title': book_info['title'],
        'authors': book_info['authors'],
        'timestamp': timestamp
    })

@app.route('/api/books', methods=['GET'])
def get_books():
    """Get all scanned books"""
    books = []
    if os.path.exists(CSV_FILE):
        with open(CSV_FILE, mode="r", newline="", encoding="utf-8") as f:
            reader = csv.DictReader(f)
            for row in reader:
                books.append(row)
    
    # Return in reverse order (newest first)
    return jsonify(books[::-1])

@app.route('/api/stats', methods=['GET'])
def get_stats():
    """Get statistics"""
    count = 0
    if os.path.exists(CSV_FILE):
        with open(CSV_FILE, mode="r", newline="", encoding="utf-8") as f:
            reader = csv.DictReader(f)
            count = sum(1 for row in reader)
    
    return jsonify({'total_books': count})

@app.route('/api/export', methods=['GET'])
def export_csv():
    """Export the CSV file"""
    if os.path.exists(CSV_FILE):
        return send_file(CSV_FILE, as_attachment=True, 
                        download_name=f'books_export_{datetime.now().strftime("%Y%m%d_%H%M%S")}.csv')
    return jsonify({'error': 'No data to export'}), 404

@app.route('/api/delete/<isbn>', methods=['DELETE'])
def delete_book(isbn):
    """Delete a book entry"""
    if not os.path.exists(CSV_FILE):
        return jsonify({'error': 'No data found'}), 404
    
    rows = []
    found = False
    with open(CSV_FILE, mode="r", newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for row in reader:
            if row['isbn'] != isbn:
                rows.append(row)
            else:
                found = True
    
    if not found:
        return jsonify({'error': 'Book not found'}), 404
    
    with open(CSV_FILE, mode="w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=["isbn", "title", "authors", "timestamp"])
        writer.writeheader()
        writer.writerows(rows)
    
    return jsonify({'success': True})

def check_duplicate(isbn):
    """Check if ISBN already exists in CSV"""
    if not os.path.exists(CSV_FILE):
        return False
    
    with open(CSV_FILE, mode="r", newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for row in reader:
            if row['isbn'] == isbn:
                return True
    return False

def get_book_info(isbn):
    """Lookup book information from Google Books API"""
    clean = ''.join(c for c in str(isbn) if c.isalnum())
    url = "https://www.googleapis.com/books/v1/volumes"
    params = {"q": f"isbn:{clean}"}
    
    try:
        response = requests.get(url, params=params, timeout=5)
        response.raise_for_status()
        data = response.json()
        
        if "items" in data and len(data["items"]) > 0:
            volume_info = data["items"][0]["volumeInfo"]
            return {
                "title": volume_info.get("title", "Title not found"),
                "authors": ", ".join(volume_info.get("authors", ["Author not found"]))
            }
        else:
            return {
                "title": "No book found",
                "authors": "N/A"
            }
    except Exception as e:
        return {
            "title": f"Error: {str(e)[:30]}",
            "authors": "N/A"
        }

if __name__ == '__main__':
    # Use 0.0.0.0 to make it accessible on your network
    app.run(host='0.0.0.0', port=5000, debug=True)
