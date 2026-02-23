import tensorflow as tf
import numpy as np
from PIL import Image
import os

class ImageClassifier:
    """
    A class to classify images using TensorFlow Lite model.
    Predicts which waste category an image belongs to: Paper, Plastic, or Organic.
    """
    
    def __init__(self, model_path, labels_path):
        """
        Initialize the classifier with model and labels.
        
        Args:
            model_path (str): Path to the .tflite model file
            labels_path (str): Path to the labels.txt file
        """
        self.model_path = model_path
        self.labels_path = labels_path
        
        # Load the labels
        self.labels = self.load_labels(labels_path)
        
        # Load the TensorFlow Lite model
        self.interpreter = self.load_model(model_path)
        
        # Get input and output details
        self.input_details = self.interpreter.get_input_details()
        self.output_details = self.interpreter.get_output_details()
        
        # Get input shape (expected image dimensions)
        self.input_shape = self.input_details[0]['shape']
        self.input_height = self.input_shape[1]
        self.input_width = self.input_shape[2]
        
        print(f"Model loaded successfully. Input shape: {self.input_shape}")
        print(f"Labels: {self.labels}")
    
    def load_model(self, model_path):
        """
        Load the TensorFlow Lite model.
        
        Args:
            model_path (str): Path to the .tflite model file
            
        Returns:
            Interpreter: TensorFlow Lite interpreter instance
        """
        if not os.path.exists(model_path):
            raise FileNotFoundError(f"Model file not found: {model_path}")
        
        interpreter = tf.lite.Interpreter(model_path=model_path)
        interpreter.allocate_tensors()
        return interpreter
    
    def load_labels(self, labels_path):
        """
        Load the class labels from file.
        
        Args:
            labels_path (str): Path to the labels.txt file
            
        Returns:
            dict: Dictionary mapping label indices to label names
        """
        if not os.path.exists(labels_path):
            raise FileNotFoundError(f"Labels file not found: {labels_path}")
        
        labels = {}
        with open(labels_path, 'r') as f:
            for line in f:
                line = line.strip()
                if line:
                    parts = line.split(' ', 1)
                    if len(parts) == 2:
                        label_id = int(parts[0])
                        label_name = parts[1]
                        labels[label_id] = label_name
        
        return labels
    
    def preprocess_image(self, image_path):
        """
        Preprocess the image for model inference.
        
        Args:
            image_path (str): Path to the image file
            
        Returns:
            np.ndarray: Preprocessed image array
        """
        if not os.path.exists(image_path):
            raise FileNotFoundError(f"Image file not found: {image_path}")
        
        # Load and resize image
        image = Image.open(image_path).convert('RGB')
        image = image.resize((self.input_width, self.input_height), Image.LANCZOS)
        
        # Convert to numpy array
        image_data = np.asarray(image)
        
        # Normalize if needed (adjust based on your model's requirements)
        # Most models expect values in range [0, 1] or [-1, 1]
        if image_data.max() > 1.0:
            image_data = image_data.astype(np.float32) / 255.0
        else:
            image_data = image_data.astype(np.float32)
        
        # Add batch dimension
        image_data = np.expand_dims(image_data, axis=0)
        
        return image_data
    
    def classify(self, image_path):
        """
        Classify an image and return the predicted label and confidence.
        
        Args:
            image_path (str): Path to the image file
            
        Returns:
            tuple: (label_index, label_name, confidence)
        """
        # Preprocess the image
        input_data = self.preprocess_image(image_path)
        
        # Set the input tensor
        self.interpreter.set_tensor(self.input_details[0]['index'], input_data)
        
        # Run inference
        self.interpreter.invoke()
        
        # Get the output
        output_data = self.interpreter.get_tensor(self.output_details[0]['index'])
        
        # Get prediction
        predictions = output_data[0]
        predicted_class = np.argmax(predictions)
        confidence = predictions[predicted_class]
        
        # Get label name
        label_name = self.labels.get(predicted_class, f"Unknown (class {predicted_class})")
        
        return predicted_class, label_name, confidence
    
    def get_label_name(self, label_index):
        """
        Get the label name from the index.
        
        Args:
            label_index (int): The label index
            
        Returns:
            str: The label name
        """
        return self.labels.get(label_index, f"Unknown (class {label_index})")
    
    def get_all_labels(self):
        """
        Get all available labels.
        
        Returns:
            dict: Dictionary of all labels
        """
        return self.labels.copy()


# Test the classifier
if __name__ == '__main__':
    # Example usage
    model_path = "../Application/model/model_unquant.tflite"
    labels_path = "../Application/model/labels.txt"
    
    try:
        classifier = ImageClassifier(model_path, labels_path)
        
        # Test with an image (replace with actual image path)
        test_image = "test_image.jpg"
        if os.path.exists(test_image):
            label_id, label_name, confidence = classifier.classify(test_image)
            print(f"\nPrediction: {label_name}")
            print(f"Confidence: {confidence:.4f}")
        else:
            print(f"Test image not found: {test_image}")
    except Exception as e:
        print(f"Error: {e}")
