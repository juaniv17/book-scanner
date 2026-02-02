# 📚 Book Scanner Web App

A mobile-friendly web application for scanning book barcodes and automatically looking up book information using ISBN numbers.

## Features

- 📱 Mobile-optimized camera barcode scanning
- 🔍 Automatic book information lookup via Google Books API
- 💾 CSV storage of scanned books
- ⌨️ Manual ISBN entry option
- 📊 Statistics tracking
- 🗑️ Delete entries
- 🌐 Works on any device with a camera

## Quick Start

### Local Development

1. Clone this repository:
   ```bash
   git clone https://github.com/YOUR-USERNAME/book-scanner.git
   cd book-scanner
   ```

2. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

3. Run the app:
   ```bash
   python app.py
   ```

4. Open your browser to `http://localhost:5000`

### Deploy to Render

1. Fork this repository
2. Create a new Web Service on [Render](https://render.com)
3. Connect your GitHub repository
4. Use these settings:
   - Build Command: `pip install -r requirements.txt`
   - Start Command: `python app.py`
5. Deploy!

## Technologies Used

- **Backend:** Flask (Python)
- **Frontend:** HTML, CSS, JavaScript
- **Barcode Scanning:** ZXing library
- **Book API:** Google Books API

## How to Use

1. Open the app on your phone
2. Tap "Start Camera" and allow camera permission
3. Point your camera at a book's barcode
4. The app automatically scans and looks up the book
5. View your collection below!

## License

MIT License - Feel free to use and modify!
