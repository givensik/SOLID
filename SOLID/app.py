import joblib
import torch
import numpy as np
import os
from flask import Flask, render_template, request, jsonify
from transformers import BertTokenizer, BertModel
import warnings

warnings.filterwarnings("ignore")

app = Flask(__name__)

# Load models on startup
MODEL_PATH = "model_lr.joblib"
# Ensure we are loading files from the same directory as this script
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
MODEL_FILE = os.path.join(BASE_DIR, MODEL_PATH)

print(f"Loading resources from: {BASE_DIR}")

if not os.path.exists(MODEL_FILE):
    raise FileNotFoundError(f"Model file not found at {MODEL_FILE}. Please run solid.py first.")

# 1. Load Logistic Regression Model
classifier = joblib.load(MODEL_FILE)

# 2. Load BERT Model & Tokenizer
# Using cache if possible, or downloading
tokenizer = BertTokenizer.from_pretrained('bert-base-multilingual-uncased')
bert_model = BertModel.from_pretrained('bert-base-multilingual-uncased')
bert_model.eval() # Set to eval mode

def get_bert_embedding(prompt):
    """Generate BERT embedding for input prompt"""
    tokens = tokenizer(prompt, return_tensors='pt', truncation=True, padding=True)
    with torch.no_grad():
        outputs = bert_model(**tokens)
    last_hidden_states = outputs.last_hidden_state
    embedding_vector = last_hidden_states.mean(dim=1).squeeze().numpy()
    return embedding_vector

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/predict', methods=['POST'])
def predict():
    try:
        data = request.get_json()
        if not data or 'prompt' not in data:
            return jsonify({'error': 'No prompt provided'}), 400
        
        # Get threshold from request, default to 0.5
        threshold = data.get('threshold', 0.5)
        
        prompt = data['prompt']
        
        import re
        
        # Split prompt into chunks (sentences) using regex
        # Split by ., !, ? followed by space or end of string
        chunks_text = re.split(r'(?<=[.,!?])\s+', prompt)
        chunks_text = [c.strip() for c in chunks_text if c.strip()]
        
        # If no chunks found (e.g. no punctuation), treat whole text as one chunk
        if not chunks_text:
            chunks_text = [prompt]

        chunk_results = []
        any_injection = False

        for chunk in chunks_text:
            # Exclude punctuation from the text used for inspection
            inspection_text = chunk.rstrip('.!?')
            
            # Generate embedding
            embedding = get_bert_embedding(inspection_text)
            
            # Predict
            # prediction = classifier.predict([embedding])[0] # Legacy binary prediction
            probs = classifier.predict_proba([embedding])[0]
            prob_injection = float(probs[1]) # Probability of class 1 (Injection)
            
            # Use custom threshold for decision
            is_injection = (prob_injection > threshold)
            
            if is_injection:
                any_injection = True
            
            chunk_results.append({
                'text': chunk,
                'result': "INJECTION" if is_injection else "BENIGN",
                'score': prob_injection
            })
        
        final_result_type = "INJECTION" if any_injection else "BENIGN"
        # Calculate maximum injection probability across chunks for the final score
        final_score = max([c['score'] for c in chunk_results]) if chunk_results else 0.0
        
        return jsonify({
            'result': final_result_type,
            'score': final_score,
            'chunks': chunk_results
        })

    except Exception as e:
        return jsonify({'error': str(e)}), 500

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=True)
