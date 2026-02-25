from flask import Flask, request, jsonify
import base64
import pdfplumber
import io
import os
from dotenv import load_dotenv

app = Flask(__name__)

# Load environment variables from .env file
load_dotenv()

# Read API key from environment (populated by .env)
API_KEY = os.environ.get("API_KEY")
if not API_KEY:
    raise ValueError("API_KEY environment variable is not set!")

@app.route('/extract', methods=['POST'])
def extract_text():

    # Security check
    api_key = request.headers.get('X-API-Key')
    if api_key != API_KEY:
        return jsonify({"error": "Unauthorized"}), 401

    # Get data from Power Automate
    data = request.get_json()
    
    if not data or 'file_content' not in data:
        return jsonify({"error": "Missing file_content"}), 400

    try:
        # Decode base64 PDF bytes
        file_bytes = base64.b64decode(data['file_content'])
        
        # Extract text page by page
        extracted_text = ""
        page_count = 0
        
        with pdfplumber.open(io.BytesIO(file_bytes)) as pdf:
            page_count = len(pdf.pages)
            for page in pdf.pages:
                text = page.extract_text()
                if text:
                    extracted_text += text + "\n"

        return jsonify({
            "status": "success",
            "text": extracted_text,
            "page_count": page_count,
            "filename": data.get('filename', 'unknown')
        }), 200

    except Exception as e:
        return jsonify({"error": str(e)}), 500


if __name__ == '__main__':
    app.run(host='0.0.0.0', port=8000, debug=False)