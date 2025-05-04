import model_training
import re

class Classifier:

    def __init__(self):
        self.model = model_training.load_model()


    def preprocess_text(self, text):
        """Simple text preprocessing function."""
        # Convert to lowercase
        text = text.lower()
        # Remove special characters
        text = re.sub(r'[^\w\s]', ' ', text)
        # Remove extra spaces
        text = re.sub(r'\s+', ' ', text).strip()
        return text
    


    def predict_command_category(self, command):
        """Predict the category of a given command."""
        processed_command = self.preprocess_text(command)
        prediction = self.model.predict([processed_command])[0]
        probabilities = self.model.predict_proba([processed_command])[0]
        
        # Get confidence score for the prediction
        category_index = self.model.classes_.tolist().index(prediction)
        confidence = probabilities[category_index]
        
        return {
            'category': prediction,
            'confidence': confidence,
            'all_probabilities': {
                category: prob for category, prob in zip(self.model.classes_, probabilities)
            }
        }