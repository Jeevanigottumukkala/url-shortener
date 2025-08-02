from flask import Flask, jsonify, request, redirect, abort
import threading
import time
from .utils import is_valid_url, generate_code

app = Flask(__name__)
# In-memory storage for URL mappings and stats
url_store = {}
lock = threading.Lock()

def create_short_url(code):
    return request.host_url.rstrip('/') + '/' + code

@app.route('/')
def health_check():
    return jsonify({
        "status": "healthy",
        "service": "URL Shortener API"
    })

@app.route('/api/health')
def api_health():
    return jsonify({
        "status": "ok",
        "message": "URL Shortener API is running"
    })
# Shorten URL endpoint
@app.route('/api/shorten', methods=['POST'])
def shorten_url():
    data = request.get_json()
    if not data or 'url' not in data:
        return jsonify({"error": "Missing 'url' in request body"}), 400
    long_url = data['url']
    if not is_valid_url(long_url):
        return jsonify({"error": "Invalid URL"}), 400
    # Generate unique short code
    with lock:
        for _ in range(10):
            code = generate_code()
            if code not in url_store:
                break
        else:
            return jsonify({"error": "Could not generate unique code"}), 500
        url_store[code] = {
            'url': long_url,
            'clicks': 0,
            'created_at': time.strftime('%Y-%m-%dT%H:%M:%S')
        }
    return jsonify({
        "short_code": code,
        "short_url": create_short_url(code)
    })

# Redirect endpoint
@app.route('/<code>', methods=['GET'])
def redirect_short_url(code):
    with lock:
        entry = url_store.get(code)
        if not entry:
            abort(404, description="Short code not found")
        entry['clicks'] += 1
        target_url = entry['url']
    return redirect(target_url)

# Analytics endpoint
@app.route('/api/stats/<code>', methods=['GET'])
def stats(code):
    with lock:
        entry = url_store.get(code)
        if not entry:
            return jsonify({"error": "Short code not found"}), 404
        return jsonify({
            "url": entry['url'],
            "clicks": entry['clicks'],
            "created_at": entry['created_at']
        })

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=True)