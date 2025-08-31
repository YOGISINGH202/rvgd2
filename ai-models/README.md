# AI Models for Rajasthan Voice Tour Guide

## Overview
This directory contains all AI models, datasets, and training code for the question-answering system.

## Directory Structure
```
ai-models/
├── datasets/          # Training data
├── models/           # Trained models
├── training/         # Model training scripts
├── inference/        # Model inference code
└── README.md         # This file
```

## Getting Started

### 1. Install Dependencies
```bash
pip install -r requirements.txt
```

### 2. Train the Model
```bash
cd training
python train_nlp_model.py
```

### 3. Test Inference
```bash
cd inference
python qa_inference.py
```

## Model Details
- **Base Model**: distilbert-base-multilingual-cased
- **Task**: Question Answering
- **Languages**: English, Hindi, and other Indian languages
- **Training Data**: Rajasthan tourism Q&A pairs

## API Integration
The trained model is automatically loaded by the backend service at `backend/services/ai_qa_service.py`.

## Contributing
1. Add new Q&A pairs to `datasets/qa_pairs.json`
2. Retrain the model using `training/train_nlp_model.py`
3. Test the updated model with `inference/qa_inference.py`
