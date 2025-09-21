# JioMart Order Tracker - Flask Edition

A Flask web application to track JioMart orders without CORS issues.

## Features

- ✅ No CORS issues - Flask backend handles all API calls
- 🎨 Beautiful, responsive UI with smooth animations
- 📱 Mobile-friendly design
- 🚀 Fast and reliable order tracking
- 🔒 Secure server-side API calls

## How to Run

### Method 1: Using Python directly
```bash
pip install -r requirements.txt
python app.py
```

### Method 2: Using Flask command
```bash
pip install -r requirements.txt
export FLASK_APP=app.py
export FLASK_ENV=development
flask run --host=0.0.0.0 --port=5000
```

## Usage

1. Open your browser and go to `http://localhost:5000`
2. Fill in your JioMart credentials:
   - Auth Token (from JioMart login session)
   - User ID
   - Order ID
   - Shipment ID
3. Click "Track Order" to get real-time order status

## How it Works

- **Frontend**: Clean HTML/CSS/JavaScript interface
- **Backend**: Flask server acts as a proxy to JioMart API
- **No CORS Issues**: All external API calls are made server-side
- **Same Logic**: Uses the exact same multipart form data as your working Python script

## API Endpoint

- `POST /api/track-order`: Accepts JSON with order tracking parameters
- Returns structured order information including tracking status and item details

## Configuration

Default values are pre-filled in the form, but you can modify them in `app.py` if needed.