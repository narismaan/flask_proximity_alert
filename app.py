from flask import Flask, request, jsonify
from geopy.distance import geodesic
from flask_cors import CORS

app = Flask(__name__)
CORS(app)

# Store history in memory
history = []

@app.route('/check_proximity', methods=['POST'])  # Underscore to match your logs
def check_proximity():
    data = request.get_json()
    warehouse_coords = tuple(data['warehouse'])  # [lat, lng]
    delivery_coords = tuple(data['delivery'])    # [lat, lng]
    radius = data.get('radius', 250)             # in meters

    distance = geodesic(warehouse_coords, delivery_coords).meters
    is_within_range = distance <= radius

    result = {
        'distance': round(distance, 2),
        'within_range': is_within_range,
        'warehouse': warehouse_coords,
        'delivery': delivery_coords,
        'radius': radius
    }

    # Save in history
    history.append(result)
    print(f"Added to history. Total entries: {len(history)}")  # Debug log

    return jsonify(result)

@app.route('/proximity_history', methods=['GET'])  # Underscore to match pattern
def get_history():
    print(f"History requested. Returning {len(history)} entries")  # Debug log
    return jsonify(history)

# Also add hyphen version as alias
@app.route('/proximity-history', methods=['GET'])
def get_history_alias():
    print(f"History requested via alias. Returning {len(history)} entries")  # Debug log
    return jsonify(history)

# Add a test endpoint to verify the app is working
@app.route('/test', methods=['GET'])
def test():
    return jsonify({
        'status': 'Flask app is running!',
        'endpoints': [
            '/check_proximity (POST)',
            '/proximity_history (GET)', 
            '/proximity-history (GET)',
            '/test (GET)'
        ],
        'history_count': len(history)
    })

if __name__ == "__main__":
    import os
    port = int(os.environ.get("PORT", 5000))  
    app.run(host="0.0.0.0", port=port, debug=False)
