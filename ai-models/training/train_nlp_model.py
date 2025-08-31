"""
Training script for AI-powered Q&A model using HuggingFace Transformers
Fine-tunes DistilBERT for question-answering on Rajasthan tourism data
"""

import os
import json
import torch
import logging
from transformers import (
    AutoTokenizer, 
    AutoModelForQuestionAnswering, 
    Trainer, 
    TrainingArguments,
    default_data_collator
)
from datasets import Dataset
import numpy as np
from typing import Dict, List, Tuple

# Set up logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('training.log'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

class QADatasetPreprocessor:
    """Handles preprocessing of QA dataset for training"""
    
    def __init__(self, model_name: str = "distilbert-base-multilingual-cased"):
        self.model_name = model_name
        self.tokenizer = AutoTokenizer.from_pretrained(model_name)
        
    def load_dataset(self, dataset_path: str) -> List[Dict]:
        """Load QA pairs from JSON file"""
        try:
            with open(dataset_path, 'r', encoding='utf-8') as f:
                data = json.load(f)
            logger.info(f"Loaded {len(data)} QA pairs from {dataset_path}")
            return data
        except Exception as e:
            logger.error(f"Failed to load dataset: {e}")
            raise
    
    def prepare_training_examples(self, data: List[Dict]) -> List[Dict]:
        """Convert raw QA data to training examples"""
        examples = []
        for item in data:
            # For question-answering, we need context and the answer position
            # In this case, we'll treat the answer as the context since it contains the information
            examples.append({
                "question": item["question"],
                "context": item["answer"],  # Using answer as context for training
                "answers": {
                    "text": [item["answer"]],
                    "answer_start": [0]
                }
            })
        return examples
    
    def tokenize_examples(self, examples: List[Dict], max_length: int = 512) -> Dataset:
        """Tokenize examples for model training"""
        dataset = Dataset.from_list(examples)
        
        def tokenize_function(examples_batch):
            # Tokenize questions and contexts
            tokenized_examples = self.tokenizer(
                examples_batch["question"],
                examples_batch["context"],
                truncation=True,
                padding="max_length",
                max_length=max_length,
                return_overflowing_tokens=True,
                return_offsets_mapping=True,
                stride=128,
            )
            
            # Since one example might give us several features if it has a long context,
            # we need a map from a feature to its corresponding example
            sample_mapping = tokenized_examples.pop("overflow_to_sample_mapping")
            offset_mapping = tokenized_examples.pop("offset_mapping")
            
            # Initialize labels
            tokenized_examples["start_positions"] = []
            tokenized_examples["end_positions"] = []
            
            for i, offsets in enumerate(offset_mapping):
                # We will label impossible answers with the index of the CLS token.
                input_ids = tokenized_examples["input_ids"][i]
                cls_index = input_ids.index(self.tokenizer.cls_token_id)
                
                # Grab the sequence corresponding to that example (to know what is the context and what is the question).
                sequence_ids = tokenized_examples.sequence_ids(i)
                
                # One example can give several spans, this is the index of the example containing this span of text.
                sample_index = sample_mapping[i]
                answers = examples_batch["answers"][sample_index]
                
                # If no answers are given, set the cls_index as answer.
                if len(answers["answer_start"]) == 0:
                    tokenized_examples["start_positions"].append(cls_index)
                    tokenized_examples["end_positions"].append(cls_index)
                else:
                    # Start/end character index of the answer in the text.
                    start_char = answers["answer_start"][0]
                    end_char = start_char + len(answers["text"][0])
                    
                    # Start token index of the current span in the text.
                    token_start_index = 0
                    while sequence_ids[token_start_index] != 1:
                        token_start_index += 1
                    
                    # End token index of the current span in the text.
                    token_end_index = len(input_ids) - 1
                    while sequence_ids[token_end_index] != 1:
                        token_end_index -= 1
                    
                    # Detect if the answer is out of the span (in which case this feature is labeled with the CLS index).
                    if not (offsets[token_start_index][0] <= start_char and offsets[token_end_index][1] >= end_char):
                        tokenized_examples["start_positions"].append(cls_index)
                        tokenized_examples["end_positions"].append(cls_index)
                    else:
                        # Otherwise move the token_start_index and token_end_index to the two ends of the answer.
                        # Note: we could go after the last offset if the answer is the last word (edge case).
                        while token_start_index < len(offsets) and offsets[token_start_index][0] <= start_char:
                            token_start_index += 1
                        tokenized_examples["start_positions"].append(token_start_index - 1)
                        
                        while offsets[token_end_index][1] >= end_char:
                            token_end_index -= 1
                        tokenized_examples["end_positions"].append(token_end_index + 1)
            
            return tokenized_examples
        
        tokenized_dataset = dataset.map(
            tokenize_function,
            batched=True,
            remove_columns=dataset.column_names
        )
        
        return tokenized_dataset

def train_model():
    """Main training function"""
    try:
        logger.info("Starting AI model training...")
        
        # Initialize preprocessor
        preprocessor = QADatasetPreprocessor()
        
        # Load and prepare dataset
        dataset_path = os.path.join("..", "datasets", "qa_pairs.json")
        raw_data = preprocessor.load_dataset(dataset_path)
        training_examples = preprocessor.prepare_training_examples(raw_data)
        
        # Tokenize examples
        tokenized_dataset = preprocessor.tokenize_examples(training_examples)
        logger.info(f"Tokenized dataset with {len(tokenized_dataset)} examples")
        
        # Initialize model
        model_name = "distilbert-base-multilingual-cased"
        model = AutoModelForQuestionAnswering.from_pretrained(model_name)
        logger.info(f"Loaded model: {model_name}")
        
        # Define training arguments
        training_args = TrainingArguments(
            output_dir="./results",
            num_train_epochs=3,
            per_device_train_batch_size=8,
            gradient_accumulation_steps=2,
            warmup_steps=500,
            weight_decay=0.01,
            logging_dir="./logs",
            logging_steps=10,
            save_steps=500,
            evaluation_strategy="no",
            save_total_limit=2,
            load_best_model_at_end=False,
            push_to_hub=False,
            report_to=None,
        )
        
        # Initialize trainer
        trainer = Trainer(
            model=model,
            args=training_args,
            train_dataset=tokenized_dataset,
            data_collator=default_data_collator,
        )
        
        # Train the model
        logger.info("Starting training...")
        trainer.train()
        
        # Save the model
        output_model_path = os.path.join("..", "models")
        os.makedirs(output_model_path, exist_ok=True)
        
        model.save_pretrained(output_model_path)
        preprocessor.tokenizer.save_pretrained(output_model_path)
        
        logger.info(f"Model saved to {output_model_path}")
        logger.info("Training completed successfully!")
        
        return True
        
    except Exception as e:
        logger.error(f"Training failed: {e}")
        raise

if __name__ == "__main__":
    train_model()
