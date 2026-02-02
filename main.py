from flask import Flask, request, jsonify
from flask_cors import CORS
from youtube_transcript_api import YouTubeTranscriptApi
import re

app = Flask(__name__)
CORS(app)

def get_id(url):
    regex = r"(?:v=|\/)([0-9A-Za-z_-]{11}).*"
    match = re.search(regex, url)
    return match.group(1) if match else None

@app.route('/get_transcript', methods=['GET'])
def fetch_text():
    video_url = request.args.get('url')
    video_id = get_id(video_url)
    
    if not video_id:
        return jsonify({"error": "Sahi YouTube link dalain"}), 400

    try:
        ytt_api = YouTubeTranscriptApi()
        # Fetch data
        srt = ytt_api.fetch(video_id)
        
        # Sahi tareeka: Har snippet mein se sirf '.text' nikalna
        # Chunkay ye list of objects hai, hum isay loop karenge
        clean_text = ""
        
        # Agar ye aapki screen wala object hai, to hum uske snippets access karenge
        snippets = srt.snippets if hasattr(srt, 'snippets') else srt
        
        for segment in snippets:
            # Segment se text nikalna
            clean_text += segment.text + " "
            
        return jsonify({"transcript": clean_text.strip()})
    except Exception as e:
        return jsonify({"error": str(e)}), 500

if __name__ == '__main__':
    app.run(debug=True, port=5000)