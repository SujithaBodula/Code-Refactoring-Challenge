from flask import Blueprint, request, jsonify, redirect, abort
from .models import URLMapping
from .utils import validate_url, generate_short_code
import time

shortener_bp = Blueprint('shortener', __name__)

url_mapping = {}

@shortener_bp.route('/api/shorten', methods=['POST'])
def shorten_url():
    data = request.get_json()
    long_url = data.get('url')

    if not validate_url(long_url):
        return jsonify({'error': 'Invalid URL'}), 400

    short_code = generate_short_code()
    creation_time = time.time()
    url_mapping[short_code] = URLMapping(long_url, short_code, 0, creation_time)

    short_url = f"http://localhost:5000/{short_code}"
    return jsonify({'short_code': short_code, 'short_url': short_url}), 201

@shortener_bp.route('/<short_code>', methods=['GET'])
def redirect_to_url(short_code):
    mapping = url_mapping.get(short_code)
    if not mapping:
        return abort(404)

    mapping.click_count += 1
    return redirect(mapping.long_url)

@shortener_bp.route('/api/stats/<short_code>', methods=['GET'])
def get_url_stats(short_code):
    mapping = url_mapping.get(short_code)
    if not mapping:
        return abort(404)

    return jsonify({
        'url': mapping.long_url,
        'clicks': mapping.click_count,
        'created_at': time.strftime('%Y-%m-%dT%H:%M:%S', time.localtime(mapping.creation_time))
    })