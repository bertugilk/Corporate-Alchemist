import requests
from flask import Flask, request, jsonify, render_template 
from pypdf import PdfReader
from docx import Document

app = Flask(__name__)

# Llama.cpp server adresi (Arka planda çalışmalı)
LLAMA_SERVER_URL = "http://127.0.0.1:8080/completion"

def create_prompt(user_input):
    return f"""<|begin_of_text|><|start_header_id|>system<|end_header_id|>

Sen kaba metinleri kurumsal ve kibar bir dile çeviren bir asistansın.<|eot_id|><|start_header_id|>user<|end_header_id|>

Aşağıdaki gayriresmi metni kurumsal ve kibar bir dile çevir.
Girdi: {user_input}<|eot_id|><|start_header_id|>assistant<|end_header_id|>

"""

def query_llama(text_chunk):
    """Metin parçasını Llama Server'a gönderir."""
    try:
        response = requests.post(
            LLAMA_SERVER_URL, 
            json={
                "prompt": create_prompt(text_chunk),
                "n_predict": 256,
                "temperature": 0.1,
                "stop": ["<|eot_id|>"]
            }
        )
        if response.status_code == 200:
            return response.json()['content'].strip()
        return "[Hata: Model cevap vermedi]"
    except Exception as e:
        print(f"Server Hatası: {e}")
        return "[Sunucu Bağlantı Hatası]"

def extract_text_from_file(file, ext):
    """Dosyadan ham metni çıkarır."""
    text = ""
    try:
        if ext == 'txt':
            text = file.read().decode('utf-8')
        elif ext == 'pdf':
            reader = PdfReader(file)
            for page in reader.pages:
                text += page.extract_text() + "\n"
        elif ext == 'docx':
            doc = Document(file)
            for para in doc.paragraphs:
                text += para.text + "\n"
    except Exception as e:
        print(f"Dosya okuma hatası: {e}")
        return ""
    return text

@app.route('/')
def home():
    return render_template('index.html')

@app.route('/predict', methods=['POST'])
def predict():
    data = request.get_json()
    text = data.get('text', '')
    if not text:
        return jsonify({"error": "Metin boş olamaz"}), 400
        
    result = query_llama(text)
    return jsonify({"kurumsal_cevirisi": result})

@app.route('/upload', methods=['POST'])
def upload_file():
    if 'file' not in request.files:
        return jsonify({"error": "Dosya yüklenmedi"}), 400
    
    file = request.files['file']
    if file.filename == '':
        return jsonify({"error": "Dosya seçilmedi"}), 400

    ext = file.filename.rsplit('.', 1)[1].lower() if '.' in file.filename else ''
    if ext not in ['txt', 'pdf', 'docx']:
        return jsonify({"error": "Geçersiz format. Sadece .txt, .pdf, .docx"}), 400

    raw_text = extract_text_from_file(file, ext)
    if not raw_text.strip():
        return jsonify({"error": "Dosya içeriği okunamadı veya boş."}), 400

    paragraphs = [p for p in raw_text.split('\n') if len(p.strip()) > 5]
    
    full_response = []
    
    for p in paragraphs:
        translated = query_llama(p)
        full_response.append(translated)

    final_text = "\n\n".join(full_response)
    
    return jsonify({"kurumsal_cevirisi": final_text})

if __name__ == '__main__':
    print("🚀 Kurumsal Simyacı Pro Yayında: http://127.0.0.1:5000")
    app.run(port=5000, debug=True)