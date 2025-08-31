# AI Training Guide

## Overview
This guide explains how to train and deploy the AI-powered question-answering model for the Rajasthan Voice Tour Guide application.

## Prerequisites
- Python 3.8+
- PyTorch
- HuggingFace Transformers
- Datasets library
- CUDA support (optional, for GPU training)

## Training Process

### 1. Prepare Dataset
The training dataset should be in JSON format with question-answer pairs:

```json
[
  {
    "question": "What's the story behind the blue doors of Jodhpur?",
    "answer": "The blue doors symbolize spiritual purity..."
  }
]
```

### 2. Run Training Script
```bash
cd ai-models/training
python train_nlp_model.py
```

### 3. Model Output
The trained model will be saved to `ai-models/models/` directory.

## Model Architecture
- Base model: `distilbert-base-multilingual-cased`
- Task: Question Answering
- Languages: English, Hindi, and other Indian languages

## Deployment
The trained model is automatically loaded by the backend service at startup.

## Testing
Use the `/ai/test` endpoint to verify model functionality.
