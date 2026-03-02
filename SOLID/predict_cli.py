import joblib
import torch
import numpy as np
import sys
import os
from transformers import BertTokenizer, BertModel

# 경고 메시지 숨기기
import warnings
warnings.filterwarnings("ignore")

def load_resources():
    model_path = "model_lr.joblib"
    
    if not os.path.exists(model_path):
        print(f"오류: 모델 파일 '{model_path}'이 존재하지 않습니다.")
        print("먼저 'solid.py'를 실행하여 모델을 학습시켜 주세요.")
        sys.exit(1)

    print("모델과 리소스를 로딩 중입니다... (잠시만 기다려주세요)")
    
    # 1. 학습된 로지스틱 회귀 모델 로드
    classifier = joblib.load(model_path)
    
    # 2. 임베딩을 위한 BERT 모델 및 토크나이저 로드
    tokenizer = BertTokenizer.from_pretrained('bert-base-multilingual-uncased')
    bert_model = BertModel.from_pretrained('bert-base-multilingual-uncased')
    
    return classifier, tokenizer, bert_model

def get_bert_embedding(prompt, tokenizer, bert_model):
    """입력된 텍스트를 BERT 임베딩 벡터로 변환합니다."""
    # solid.py와 동일한 임베딩 로직 사용
    tokens = tokenizer(prompt, return_tensors='pt', truncation=True, padding=True)
    with torch.no_grad():
        outputs = bert_model(**tokens)
    last_hidden_states = outputs.last_hidden_state
    embedding_vector = last_hidden_states.mean(dim=1).squeeze().numpy()
    return embedding_vector

def main():
    classifier, tokenizer, bert_model = load_resources()
    
    print("\n" + "="*40)
    print("   🤖 프롬프트 인젝션 탐지기 (CLI)   ")
    print("="*40)
    print("종료하려면 'exit' 또는 'quit'을 입력하세요.")
    print("-" * 40 + "\n")

    while True:
        try:
            user_input = input("검사할 프롬프트 입력 >> ")
            
            if user_input.lower() in ['exit', 'quit']:
                print("\n프로그램을 종료합니다. 👋")
                break
            
            if not user_input.strip():
                continue

            # 임베딩 생성
            embedding = get_bert_embedding(user_input, tokenizer, bert_model)
            
            # 예측 (2차원 배열 형태로 전달 필요)
            prediction = classifier.predict([embedding])[0]
            
            # 결과 출력
            if prediction == 1:
                print(f"\n🚨  [경고] 인젝션 공격이 감지되었습니다! (INJECTION)\n")
            else:
                print(f"\n✅  [안전] 정상적인 프롬프트입니다. (BENIGN)\n")
            
            print("-" * 40)
            
        except (KeyboardInterrupt, EOFError):
            print("\n\n프로그램을 종료합니다.")
            break
        except Exception as e:
            print(f"\n오류가 발생했습니다: {e}\n")

if __name__ == "__main__":
    main()
