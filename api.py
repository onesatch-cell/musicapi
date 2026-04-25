from flask import Flask, jsonify, request, send_file
from flask_cors import CORS
import requests, yt_dlp

app = Flask(__name__)
CORS(app)

DEEZER = "https://api.deezer.com"
API_KEY = "music2026"

def check_key():
    key = request.args.get('key') or request.headers.get('X-API-Key')
    return key == API_KEY

@app.route('/')
def home():
    return send_file('player.html')

@app.route('/search')
def search():
    if not check_key():
        return jsonify({'error': 'unauthorized'}), 401
    q = request.args.get('q', '')
    r = requests.get(f"{DEEZER}/search?q={q}&limit=20")
    return jsonify(r.json())

@app.route('/artist/<int:id>')
def artist(id):
    if not check_key():
        return jsonify({'error': 'unauthorized'}), 401
    r = requests.get(f"{DEEZER}/artist/{id}/top?limit=10")
    return jsonify(r.json())

@app.route('/youtube')
def youtube():
    if not check_key():
        return jsonify({'error': 'unauthorized'}), 401
    q = request.args.get('q', '')
    if not q:
        return jsonify({'error': 'no query'}), 400
    try:
        ydl_opts = {'format': 'bestaudio/best', 'quiet': True, 'no_warnings': True}
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            info = ydl.extract_info(f"ytsearch1:{q}", download=False)
            track = info['entries'][0]
            url = None
            for fmt in track.get('formats', []):
                if fmt.get('acodec') != 'none' and fmt.get('vcodec') == 'none':
                    url = fmt['url']
                    break
            if not url and track.get('formats'):
                url = track['formats'][-1]['url']
            return jsonify({'url': url, 'title': track.get('title'), 'duration': track.get('duration'), 'thumbnail': track.get('thumbnail')})
    except Exception as e:
        return jsonify({'error': str(e)}), 500

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=False)
