#!/usr/bin/env python3
"""
Edge AI Prototype: Lightweight Image Classification for Recyclable Items
========================================================================

This script implements a lightweight CNN model for classifying recyclable items
suitable for Edge AI deployment using TensorFlow Lite.

Classes: Plastic, Paper, Glass, Metal, Electronic Waste, Organic Waste

Author: AI Assignment W6
Date: November 2025
"""

import tensorflow as tf
from tensorflow import keras
from tensorflow.keras import layers
import numpy as np
import matplotlib.pyplot as plt
from sklearn.metrics import classification_report, confusion_matrix
import seaborn as sns
import os
import zipfile
from urllib.request import urlopen
import tempfile
from datetime import datetime

# Suppress TensorFlow warnings for cleaner output
tf.get_logger().setLevel('ERROR')

# Configuration
CONFIG = {
    'IMAGE_SIZE': (224, 224),  # Standard size for mobile models
    'BATCH_SIZE': 32,
    'EPOCHS': 20,
    'LEARNING_RATE': 0.001,
    'MODEL_NAME': 'recyclable_classifier',
    'NUM_CLASSES': 6,
    'CLASS_NAMES': ['Plastic', 'Paper', 'Glass', 'Metal', 'Electronic', 'Organic'],
    'DATA_DIR': './data/recyclables',
    'MODEL_DIR': './models',
    'RESULTS_DIR': './results'
}

class LightweightCNN:
    """
    Lightweight CNN architecture optimized for Edge AI deployment
    """
    
    def __init__(self, config):
        self.config = config
        self.model = None
        self.history = None
        self.x_train = None
        self.y_train = None
        self.x_test = None
        self.y_test = None
        self.x_val = None
        self.y_val = None
        
    def create_model(self):
        """
        Create lightweight CNN model architecture
        """
        model = keras.Sequential([
            # Input layer
            layers.Input(shape=(*self.config['IMAGE_SIZE'], 3)),
            
            # First Conv Block
            layers.Conv2D(16, (3, 3), activation='relu', padding='same'),
            layers.BatchNormalization(),
            layers.MaxPooling2D((2, 2)),
            layers.Dropout(0.1),
            
            # Second Conv Block
            layers.Conv2D(32, (3, 3), activation='relu', padding='same'),
            layers.BatchNormalization(),
            layers.MaxPooling2D((2, 2)),
            layers.Dropout(0.1),
            
            # Third Conv Block
            layers.Conv2D(64, (3, 3), activation='relu', padding='same'),
            layers.BatchNormalization(),
            layers.MaxPooling2D((2, 2)),
            layers.Dropout(0.2),
            
            # Fourth Conv Block
            layers.Conv2D(128, (3, 3), activation='relu', padding='same'),
            layers.BatchNormalization(),
            layers.MaxPooling2D((2, 2)),
            layers.Dropout(0.2),
            
            # Global Average Pooling (reduces parameters)
            layers.GlobalAveragePooling2D(),
            
            # Dense layers
            layers.Dense(64, activation='relu'),
            layers.Dropout(0.5),
            layers.Dense(32, activation='relu'),
            layers.Dropout(0.3),
            
            # Output layer
            layers.Dense(self.config['NUM_CLASSES'], activation='softmax')
        ])
        
        # Compile model
        model.compile(
            optimizer=keras.optimizers.Adam(learning_rate=self.config['LEARNING_RATE']),
            loss='sparse_categorical_crossentropy',
            metrics=['accuracy']
        )
        
        self.model = model
        return model
    
    def generate_sample_data(self):
        """
        Generate synthetic training data for demonstration
        In real implementation, this would load actual image data
        """
        print("Generating synthetic training data...")
        
        # Generate synthetic dataset (1000 samples per class)
        samples_per_class = 1000
        total_samples = samples_per_class * self.config['NUM_CLASSES']
        
        # Create synthetic images and labels
        X = np.random.rand(total_samples, *self.config['IMAGE_SIZE'], 3).astype(np.float32)
        y = np.random.randint(0, self.config['NUM_CLASSES'], total_samples)
        
        # Split data into train (70%), validation (15%), test (15%)
        train_size = int(0.7 * total_samples)
        val_size = int(0.15 * total_samples)
        
        self.x_train = X[:train_size]
        self.y_train = y[:train_size]
        
        self.x_val = X[train_size:train_size + val_size]
        self.y_val = y[train_size:train_size + val_size]
        
        self.x_test = X[train_size + val_size:]
        self.y_test = y[train_size + val_size:]
        
        print(f"Training samples: {len(self.x_train)}")
        print(f"Validation samples: {len(self.x_val)}")
        print(f"Test samples: {len(self.x_test)}")
        
    def train_model(self):
        """
        Train the lightweight CNN model
        """
        if self.model is None:
            self.create_model()
            
        print("\\nModel Architecture:")
        self.model.summary()
        
        # Data augmentation for better generalization
        datagen = keras.preprocessing.image.ImageDataGenerator(
            rotation_range=20,
            width_shift_range=0.2,
            height_shift_range=0.2,
            horizontal_flip=True,
            zoom_range=0.2,
            shear_range=0.2,
            fill_mode='nearest'
        )
        
        # Callbacks
        callbacks = [
            keras.callbacks.EarlyStopping(
                monitor='val_loss',
                patience=5,
                restore_best_weights=True
            ),
            keras.callbacks.ReduceLROnPlateau(
                monitor='val_loss',
                factor=0.5,
                patience=3,
                min_lr=1e-7
            ),
            keras.callbacks.ModelCheckpoint(
                filepath=os.path.join(self.config['MODEL_DIR'], 'best_model.h5'),
                monitor='val_accuracy',
                save_best_only=True
            )
        ]
        
        print("\\nTraining model...")
        # Train model
        self.history = self.model.fit(
            datagen.flow(self.x_train, self.y_train, batch_size=self.config['BATCH_SIZE']),
            steps_per_epoch=len(self.x_train) // self.config['BATCH_SIZE'],
            epochs=self.config['EPOCHS'],
            validation_data=(self.x_val, self.y_val),
            callbacks=callbacks,
            verbose=1
        )
        
        # Save final model
        os.makedirs(self.config['MODEL_DIR'], exist_ok=True)
        self.model.save(os.path.join(self.config['MODEL_DIR'], 'recyclable_classifier.h5'))
        
        return self.history
    
    def evaluate_model(self):
        """
        Evaluate the trained model
        """
        if self.model is None:
            raise ValueError("Model has not been trained yet!")
            
        print("\\nEvaluating model...")
        
        # Evaluate on test set
        test_loss, test_accuracy = self.model.evaluate(self.x_test, self.y_test, verbose=0)
        
        # Make predictions
        y_pred = self.model.predict(self.x_test, verbose=0)
        y_pred_classes = np.argmax(y_pred, axis=1)
        
        # Generate classification report
        report = classification_report(
            self.y_test, 
            y_pred_classes, 
            target_names=self.config['CLASS_NAMES'],
            output_dict=True
        )
        
        print(f"Test Accuracy: {test_accuracy:.4f}")
        print(f"Test Loss: {test_loss:.4f}")
        
        # Print detailed metrics
        print("\\nDetailed Classification Report:")
        print(classification_report(
            self.y_test, 
            y_pred_classes, 
            target_names=self.config['CLASS_NAMES']
        ))
        
        return {
            'test_accuracy': test_accuracy,
            'test_loss': test_loss,
            'classification_report': report,
            'y_true': self.y_test,
            'y_pred': y_pred_classes
        }
    
    def plot_training_history(self):
        """
        Plot training history
        """
        if self.history is None:
            raise ValueError("Model has not been trained yet!")
            
        # Create results directory
        os.makedirs(self.config['RESULTS_DIR'], exist_ok=True)
        
        # Plot training history
        fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(12, 4))
        
        # Plot accuracy
        ax1.plot(self.history.history['accuracy'], label='Training Accuracy')
        ax1.plot(self.history.history['val_accuracy'], label='Validation Accuracy')
        ax1.set_title('Model Accuracy')
        ax1.set_xlabel('Epoch')
        ax1.set_ylabel('Accuracy')
        ax1.legend()
        ax1.grid(True)
        
        # Plot loss
        ax2.plot(self.history.history['loss'], label='Training Loss')
        ax2.plot(self.history.history['val_loss'], label='Validation Loss')
        ax2.set_title('Model Loss')
        ax2.set_xlabel('Epoch')
        ax2.set_ylabel('Loss')
        ax2.legend()
        ax2.grid(True)
        
        plt.tight_layout()
        plt.savefig(os.path.join(self.config['RESULTS_DIR'], 'training_history.png'))
        plt.close()
        
    def plot_confusion_matrix(self, y_true, y_pred):
        """
        Plot confusion matrix
        """
        cm = confusion_matrix(y_true, y_pred)
        plt.figure(figsize=(10, 8))
        sns.heatmap(
            cm, 
            annot=True, 
            fmt='d', 
            cmap='Blues',
            xticklabels=self.config['CLASS_NAMES'],
            yticklabels=self.config['CLASS_NAMES']
        )
        plt.title('Confusion Matrix')
        plt.xlabel('Predicted')
        plt.ylabel('Actual')
        plt.tight_layout()
        plt.savefig(os.path.join(self.config['RESULTS_DIR'], 'confusion_matrix.png'))
        plt.close()

def convert_to_tflite(model_path, output_path):
    """
    Convert Keras model to TensorFlow Lite format
    """
    print("\\nConverting model to TensorFlow Lite...")
    
    # Load the model
    model = keras.models.load_model(model_path)
    
    # Create TFLite converter
    converter = tf.lite.TFLiteConverter.from_keras_model(model)
    
    # Apply optimizations for edge deployment
    converter.optimizations = [tf.lite.Optimize.DEFAULT]
    converter.target_spec.supported_types = [tf.float16]
    
    # Convert the model
    tflite_model = converter.convert()
    
    # Save the model
    with open(output_path, 'wb') as f:
        f.write(tflite_model)
    
    # Get model size
    model_size = os.path.getsize(output_path) / (1024 * 1024)  # MB
    
    print(f"TensorFlow Lite model saved to: {output_path}")
    print(f"Model size: {model_size:.2f} MB")
    
    return output_path, model_size

def test_tflite_model(tflite_path, x_test, y_test, class_names):
    """
    Test TensorFlow Lite model
    """
    print("\\nTesting TensorFlow Lite model...")
    
    # Load TFLite model
    interpreter = tf.lite.Interpreter(model_path=tflite_path)
    interpreter.allocate_tensors()
    
    # Get input and output details
    input_details = interpreter.get_input_details()
    output_details = interpreter.get_output_details()
    
    # Test on a sample
    test_sample = x_test[0:1]  # Take first test sample
    
    # Make prediction
    interpreter.set_tensor(input_details[0]['index'], test_sample)
    interpreter.invoke()
    
    # Get prediction
    output_data = interpreter.get_tensor(output_details[0]['index'])
    predicted_class = np.argmax(output_data[0])
    confidence = output_data[0][predicted_class]
    
    print(f"Predicted class: {class_names[predicted_class]}")
    print(f"Confidence: {confidence:.4f}")
    print(f"True class: {class_names[y_test[0]]}")
    
    return predicted_class, confidence

def main():
    """
    Main execution function
    """
    print("=" * 60)
    print("Edge AI Prototype: Recyclable Items Classification")
    print("=" * 60)
    print(f"Configuration: {CONFIG}")
    
    # Create necessary directories
    os.makedirs(CONFIG['MODEL_DIR'], exist_ok=True)
    os.makedirs(CONFIG['RESULTS_DIR'], exist_ok=True)
    
    # Initialize the CNN model
    cnn_model = LightweightCNN(CONFIG)
    
    try:
        # Generate sample data (in real implementation, load actual data)
        cnn_model.generate_sample_data()
        
        # Train the model
        history = cnn_model.train_model()
        
        # Evaluate the model
        eval_results = cnn_model.evaluate_model()
        
        # Plot training history
        cnn_model.plot_training_history()
        
        # Plot confusion matrix
        cnn_model.plot_confusion_matrix(
            eval_results['y_true'], 
            eval_results['y_pred']
        )
        
        # Convert to TensorFlow Lite
        keras_model_path = os.path.join(CONFIG['MODEL_DIR'], 'recyclable_classifier.h5')
        tflite_model_path = os.path.join(CONFIG['MODEL_DIR'], 'recyclable_classifier.tflite')
        
        tflite_path, model_size = convert_to_tflite(keras_model_path, tflite_model_path)
        
        # Test TensorFlow Lite model
        test_tflite_model(tflite_path, cnn_model.x_test, cnn_model.y_test, CONFIG['CLASS_NAMES'])
        
        # Generate deployment report
        print("\\n" + "=" * 60)
        print("DEPLOYMENT REPORT")
        print("=" * 60)
        print(f"Model Architecture: Lightweight CNN")
        print(f"Input Size: {CONFIG['IMAGE_SIZE']}")
        print(f"Number of Classes: {CONFIG['NUM_CLASSES']}")
        print(f"Test Accuracy: {eval_results['test_accuracy']:.4f}")
        print(f"Model Size (TFLite): {model_size:.2f} MB")
        print(f"Classes: {', '.join(CONFIG['CLASS_NAMES'])}")
        print("\\nEdge AI Benefits Demonstrated:")
        print("- Lightweight architecture suitable for edge devices")
        print("- TensorFlow Lite format for mobile/embedded deployment")
        print("- Optimized for real-time inference")
        print("- Reduced model size for efficient storage and transmission")
        
        # Save deployment info
        deployment_info = {
            'model_size_mb': model_size,
            'test_accuracy': float(eval_results['test_accuracy']),
            'classes': CONFIG['CLASS_NAMES'],
            'input_size': CONFIG['IMAGE_SIZE'],
            'timestamp': datetime.now().isoformat(),
            'tflite_path': tflite_path
        }
        
        import json
        with open(os.path.join(CONFIG['RESULTS_DIR'], 'deployment_info.json'), 'w') as f:
            json.dump(deployment_info, f, indent=2)
        
        print(f"\\nDeployment information saved to: {os.path.join(CONFIG['RESULTS_DIR'], 'deployment_info.json')}")
        
    except Exception as e:
        print(f"Error during execution: {str(e)}")
        raise

if __name__ == "__main__":
    main()