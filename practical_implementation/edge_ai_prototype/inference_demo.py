#!/usr/bin/env python3
"""
Edge AI Prototype - TensorFlow Lite Inference Demo
=================================================

This script demonstrates how to use the trained TensorFlow Lite model
for real-time recyclable item classification on edge devices.

Author: AI Assignment W6
Date: November 2025
"""

import tensorflow as tf
import numpy as np
import json
import os
from datetime import datetime

class RecyclableClassifier:
    """
    Lightweight classifier for recyclable items using TensorFlow Lite
    """
    
    def __init__(self, model_path):
        """
        Initialize the classifier with a TensorFlow Lite model
        
        Args:
            model_path (str): Path to the .tflite model file
        """
        self.model_path = model_path
        self.interpreter = None
        self.input_details = None
        self.output_details = None
        self.class_names = ['Plastic', 'Paper', 'Glass', 'Metal', 'Electronic', 'Organic']
        self.input_shape = None
        
        self.load_model()
    
    def load_model(self):
        """Load TensorFlow Lite model and get I/O details"""
        try:
            self.interpreter = tf.lite.Interpreter(model_path=self.model_path)
            self.interpreter.allocate_tensors()
            
            # Get input and output details
            self.input_details = self.interpreter.get_input_details()
            self.output_details = self.interpreter.get_output_details()
            
            # Extract input shape
            self.input_shape = self.input_details[0]['shape']
            print(f"Model loaded successfully!")
            print(f"Input shape: {self.input_shape}")
            print(f"Number of classes: {len(self.class_names)}")
            
        except Exception as e:
            raise RuntimeError(f"Failed to load model: {str(e)}")
    
    def preprocess_image(self, image_array):
        """
        Preprocess image for inference
        
        Args:
            image_array (numpy.ndarray): Input image as numpy array
            
        Returns:
            numpy.ndarray: Preprocessed image ready for inference
        """
        # Ensure image is float32 and normalized
        if image_array.dtype != np.float32:
            image_array = image_array.astype(np.float32)
        
        # Normalize pixel values to [0, 1] range
        if image_array.max() > 1.0:
            image_array = image_array / 255.0
        
        # Resize to expected input shape if needed
        if image_array.shape[:2] != tuple(self.input_shape[1:3]):
            import cv2  # OpenCV for resizing
            image_array = cv2.resize(image_array, (self.input_shape[2], self.input_shape[1]))
        
        # Add batch dimension if needed
        if len(image_array.shape) == 3:
            image_array = np.expand_dims(image_array, axis=0)
        
        return image_array
    
    def predict(self, image_array):
        """
        Make prediction on input image
        
        Args:
            image_array (numpy.ndarray): Input image
            
        Returns:
            dict: Prediction results with class, confidence, and all probabilities
        """
        # Preprocess image
        processed_image = self.preprocess_image(image_array)
        
        # Set input tensor
        self.interpreter.set_tensor(self.input_details[0]['index'], processed_image)
        
        # Run inference
        self.interpreter.invoke()
        
        # Get output tensor
        output_data = self.interpreter.get_tensor(self.output_details[0]['index'])
        
        # Extract predictions
        predictions = output_data[0]  # Remove batch dimension
        predicted_class_idx = np.argmax(predictions)
        confidence = float(predictions[predicted_class_idx])
        
        # Create prediction dictionary
        prediction_result = {
            'predicted_class': self.class_names[predicted_class_idx],
            'confidence': confidence,
            'class_index': int(predicted_class_idx),
            'all_probabilities': {
                self.class_names[i]: float(pred) for i, pred in enumerate(predictions)
            },
            'timestamp': datetime.now().isoformat()
        }
        
        return prediction_result
    
    def predict_multiple(self, image_arrays):
        """
        Make predictions on multiple images
        
        Args:
            image_arrays (list): List of input images
            
        Returns:
            list: List of prediction results
        """
        results = []
        
        for i, image_array in enumerate(image_arrays):
            try:
                result = self.predict(image_array)
                result['image_index'] = i
                results.append(result)
            except Exception as e:
                print(f"Error predicting for image {i}: {str(e)}")
                results.append({
                    'image_index': i,
                    'error': str(e),
                    'timestamp': datetime.now().isoformat()
                })
        
        return results
    
    def get_model_info(self):
        """
        Get information about the loaded model
        
        Returns:
            dict: Model information
        """
        if not self.interpreter:
            return None
        
        # Get model size
        model_size = os.path.getsize(self.model_path) / (1024 * 1024)  # MB
        
        return {
            'model_path': self.model_path,
            'model_size_mb': round(model_size, 2),
            'input_shape': self.input_shape,
            'output_shape': self.output_details[0]['shape'],
            'classes': self.class_names,
            'num_classes': len(self.class_names),
            'interpreter_details': {
                'input_count': len(self.input_details),
                'output_count': len(self.output_details),
                'tensor_details': [details['name'] for details in self.input_details + self.output_details]
            }
        }

def demo_with_synthetic_data():
    """
    Demonstrate the classifier with synthetic data
    """
    print("=" * 60)
    print("Edge AI Prototype - Inference Demo")
    print("=" * 60)
    
    # Model path (will be created after training)
    model_path = './models/recyclable_classifier.tflite'
    
    if not os.path.exists(model_path):
        print("Model not found. Please run train_recyclable_classifier.py first!")
        return
    
    try:
        # Initialize classifier
        classifier = RecyclableClassifier(model_path)
        
        # Display model info
        model_info = classifier.get_model_info()
        print("\\nModel Information:")
        print(json.dumps(model_info, indent=2))
        
        # Create synthetic test images
        print("\\nCreating synthetic test images...")
        test_images = []
        
        # Generate different types of synthetic images to simulate different classes
        for class_name in classifier.class_names:
            # Create synthetic image with different patterns for each class
            image = np.random.rand(*classifier.input_shape[1:])
            
            # Add class-specific patterns
            if class_name == 'Plastic':
                image[:50, :50] = 0.8  # Bright region
            elif class_name == 'Paper':
                image[50:100, 50:100] = 0.9  # White region
            elif class_name == 'Glass':
                image[25:75, 25:75] = 0.7  # Transparent effect
            elif class_name == 'Metal':
                image[10:40, 10:40] = 0.6  # Dark region
            elif class_name == 'Electronic':
                image[60:90, 60:90] = 0.85  # Circuit-like pattern
            elif class_name == 'Organic':
                image[20:60, 20:60] = 0.75  # Natural pattern
            
            test_images.append(image)
        
        # Make predictions
        print("\\nMaking predictions on test images...")
        results = classifier.predict_multiple(test_images)
        
        # Display results
        print("\\nPrediction Results:")
        print("-" * 40)
        
        for result in results:
            if 'error' in result:
                print(f"Image {result['image_index']}: Error - {result['error']}")
            else:
                print(f"Image {result['image_index']}:")
                print(f"  Predicted Class: {result['predicted_class']}")
                print(f"  Confidence: {result['confidence']:.4f}")
                print(f"  All Probabilities:")
                for class_name, prob in result['all_probabilities'].items():
                    print(f"    {class_name}: {prob:.4f}")
                print()
        
        # Performance analysis
        print("Performance Analysis:")
        print("-" * 30)
        confidences = [r['confidence'] for r in results if 'error' not in r]
        
        if confidences:
            avg_confidence = np.mean(confidences)
            max_confidence = np.max(confidences)
            min_confidence = np.min(confidences)
            
            print(f"Average Confidence: {avg_confidence:.4f}")
            print(f"Maximum Confidence: {max_confidence:.4f}")
            print(f"Minimum Confidence: {min_confidence:.4f}")
        
        print("\\nEdge AI Benefits Demonstrated:")
        print("✓ Lightweight model suitable for edge deployment")
        print("✓ Fast inference on local device")
        print("✓ No internet connection required")
        print("✓ Privacy-preserving (no data sent to cloud)")
        print("✓ Real-time classification capability")
        
        # Save demo results
        demo_results = {
            'model_info': model_info,
            'predictions': results,
            'performance_stats': {
                'avg_confidence': float(np.mean(confidences)),
                'max_confidence': float(np.max(confidences)),
                'min_confidence': float(np.min(confidences)),
                'total_predictions': len(results)
            },
            'timestamp': datetime.now().isoformat()
        }
        
        os.makedirs('./results', exist_ok=True)
        with open('./results/demo_results.json', 'w') as f:
            json.dump(demo_results, f, indent=2)
        
        print(f"\\nDemo results saved to: ./results/demo_results.json")
        
    except Exception as e:
        print(f"Error during demo: {str(e)}")
        raise

def main():
    """Main execution function"""
    demo_with_synthetic_data()

if __name__ == "__main__":
    main()