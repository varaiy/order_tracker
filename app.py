from flask import Flask, render_template, request, jsonify
import requests
import json
import uuid

app = Flask(__name__)

# Configuration
DEFAULT_CONFIG = {
    'AUTHTOKEN': 'f007bbdf05e078df59a8a5c247f878ef428fd6771324416465',
    'USERID': '176014347',
    'ORDER_ID': '17583891021049576W',
    'SHIPMENT_ID': '17583891021049576W-01'
}

ORDER_URL = "https://www.jiomart.com/api/v1/myorders/getorderdetails"

def create_multipart_data(order_id, shipment_id):
    """Create multipart form data exactly like the Python script"""
    boundary = "----WebKitFormBoundaryuEl7AJPpZ8kLPHF7"
    data = f"""------WebKitFormBoundaryuEl7AJPpZ8kLPHF7
Content-Disposition: form-data; name="orderId"

{order_id}
------WebKitFormBoundaryuEl7AJPpZ8kLPHF7
Content-Disposition: form-data; name="shipmentId"

{shipment_id}
------WebKitFormBoundaryuEl7AJPpZ8kLPHF7
Content-Disposition: form-data; name="channel"

oms
------WebKitFormBoundaryuEl7AJPpZ8kLPHF7
Content-Disposition: form-data; name="shipmentType"

ROMS
------WebKitFormBoundaryuEl7AJPpZ8kLPHF7--
"""
    return data, boundary

@app.route('/')
def index():
    """Serve the main tracking page"""
    return render_template('index.html')

@app.route('/api/track-order', methods=['POST'])
def track_order():
    """API endpoint to track JioMart orders"""
    try:
        # Get parameters from request
        data = request.get_json()
        
        auth_token = data.get('authToken', DEFAULT_CONFIG['AUTHTOKEN'])
        user_id = data.get('userId', DEFAULT_CONFIG['USERID'])
        order_id = data.get('orderId', DEFAULT_CONFIG['ORDER_ID'])
        shipment_id = data.get('shipmentId', DEFAULT_CONFIG['SHIPMENT_ID'])
        
        # Validate required fields
        if not all([auth_token, user_id, order_id, shipment_id]):
            return jsonify({
                'success': False,
                'error': 'Missing required fields'
            }), 400
        
        # Create multipart data and headers
        form_data, boundary = create_multipart_data(order_id, shipment_id)
        
        headers = {
            "accept": "application/json, text/plain, */*",
            "accept-language": "en-US,en;q=0.9",
            "authtoken": auth_token,
            "cache-control": "no-cache",
            "content-type": f"multipart/form-data; boundary={boundary}",
            "user-agent": "Mozilla/5.0 (Linux; Android 6.0; Nexus 5 Build/MRA58N) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/140.0.0.0 Mobile Safari/537.36",
            "userid": user_id
        }
        
        # Make request to JioMart API
        response = requests.post(ORDER_URL, headers=headers, data=form_data)
        
        if response.status_code != 200:
            return jsonify({
                'success': False,
                'error': f'JioMart API returned status {response.status_code}'
            }), response.status_code
        
        # Parse and return response
        order_data = response.json()
        
        return jsonify({
            'success': True,
            'data': order_data
        })
        
    except requests.exceptions.RequestException as e:
        return jsonify({
            'success': False,
            'error': f'Network error: {str(e)}'
        }), 500
    except json.JSONDecodeError as e:
        return jsonify({
            'success': False,
            'error': 'Invalid JSON response from JioMart API'
        }), 500
    except Exception as e:
        return jsonify({
            'success': False,
            'error': f'Server error: {str(e)}'
        }), 500

@app.route('/api/track-multiple-orders', methods=['POST'])
def track_multiple_orders():
    """API endpoint to track multiple JioMart orders"""
    try:
        # Get parameters from request
        data = request.get_json()
        
        auth_token = data.get('authToken')
        user_id = data.get('userId')
        order_ids = data.get('orderIds', [])
        
        # Validate required fields
        if not all([auth_token, user_id, order_ids]):
            return jsonify({
                'success': False,
                'error': 'Missing required fields'
            }), 400
        
        results = []
        
        for order_id in order_ids:
            shipment_id = f"{order_id}-01"
            
            try:
                # Create multipart data and headers
                form_data, boundary = create_multipart_data(order_id, shipment_id)
                
                headers = {
                    "accept": "application/json, text/plain, */*",
                    "accept-language": "en-US,en;q=0.9",
                    "authtoken": auth_token,
                    "cache-control": "no-cache",
                    "content-type": f"multipart/form-data; boundary={boundary}",
                    "user-agent": "Mozilla/5.0 (Linux; Android 6.0; Nexus 5 Build/MRA58N) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/140.0.0.0 Mobile Safari/537.36",
                    "userid": user_id
                }
                
                # Make request to JioMart API
                response = requests.post(ORDER_URL, headers=headers, data=form_data)
                
                if response.status_code == 200:
                    order_data = response.json()
                    results.append({
                        'orderId': order_id,
                        'shipmentId': shipment_id,
                        'success': True,
                        'data': order_data,
                        'cardId': str(uuid.uuid4())
                    })
                else:
                    results.append({
                        'orderId': order_id,
                        'shipmentId': shipment_id,
                        'success': False,
                        'error': f'API returned status {response.status_code}',
                        'cardId': str(uuid.uuid4())
                    })
                    
            except Exception as e:
                results.append({
                    'orderId': order_id,
                    'shipmentId': shipment_id,
                    'success': False,
                    'error': str(e),
                    'cardId': str(uuid.uuid4())
                })
        
        return jsonify({
            'success': True,
            'results': results
        })
        
    except Exception as e:
        return jsonify({
            'success': False,
            'error': f'Server error: {str(e)}'
        }), 500

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)