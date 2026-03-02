# SecAI

RAG 시스템에서 발생 가능한 프롬프트 인젝션 탐지 실험을 위한 `SOLID` 프로젝트 저장소입니다.

## 프로젝트 구성

```text
SecAI/
├── SOLID/                 # 프롬프트 인젝션 탐지 모델 학습/예측 코드
│   ├── solid.py           # 모델 학습 스크립트 (Logistic Regression + BERT 임베딩)
│   ├── predict_cli.py     # CLI 예측 도구
│   ├── app.py             # Flask 기반 웹 예측 API/UI
│   ├── data/              # 원본 데이터
│   └── (학습 산출물은 git 추적 제외)
└── solid_pre.py           # (현재 비어 있음)
```

## 빠른 시작 (SOLID)

### 1) 환경 준비

```bash
cd SOLID
python3 -m venv .venv
source .venv/bin/activate
pip install --upgrade pip
pip install pandas matplotlib seaborn joblib datasets pyarrow scikit-learn torch transformers flask
```

> `transformers` 모델(bert-base-multilingual-uncased)은 최초 실행 시 다운로드됩니다.

### 2) 모델 학습

```bash
python solid.py
```

학습 완료 후 `model_lr.joblib`가 생성됩니다.

### 3) 예측 실행

- CLI 예측:

```bash
python predict_cli.py
```

- Flask 웹 서버 실행:

```bash
python app.py
```

기본 주소: `http://127.0.0.1:5000`

## GitHub 업로드 전 체크리스트

- 대용량 데이터/모델 파일 포함 여부 확인 (`SOLID/data`, `*.joblib` 등)
- 민감정보(토큰/키) 포함 여부 확인
- `.gitignore`에 학습 산출물(`*.pkl`, `*.joblib`) 및 가상환경이 제외되어 있는지 확인

