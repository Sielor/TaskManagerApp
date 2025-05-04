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
    

    
    def extract_task_details(self, command):
        """Extract title, text, and date from a task command."""
        task_details = {
            'title': None,
            'text': None,
            'date': None
        }
        
        # Extract title (look for patterns like "titled X", "called X", etc.)
        title_patterns = [
            r'titled\s+([^"]+?)(?:\s+with|\s+for|\s+due|\s+scheduled|\s+to|\s+from|\s+$)',
            r'task\s+([^"]+?)(?:\s+with|\s+for|\s+due|\s+scheduled|\s+to|\s+from|\s+$)',
            r'called\s+([^"]+?)(?:\s+with|\s+for|\s+due|\s+scheduled|\s+to|\s+from|\s+$)',
            r'named\s+([^"]+?)(?:\s+with|\s+for|\s+due|\s+scheduled|\s+to|\s+from|\s+$)'
        ]
        
        for pattern in title_patterns:
            match = re.search(pattern, command)
            if match:
                task_details['title'] = match.group(1).strip()
                break
        
        # Extract text (look for "with text X", "with details X", etc.)
        text_patterns = [
            r'with\s+text\s+([^"]+?)(?:\s+for|\s+due|\s+scheduled|\s+$)',
            r'with\s+details\s+([^"]+?)(?:\s+for|\s+due|\s+scheduled|\s+$)',
            r'with\s+description\s+([^"]+?)(?:\s+for|\s+due|\s+scheduled|\s+$)',
            r'with\s+notes\s+([^"]+?)(?:\s+for|\s+due|\s+scheduled|\s+$)'
        ]
        
        for pattern in text_patterns:
            match = re.search(pattern, command)
            if match:
                task_details['text'] = match.group(1).strip()
                break
        
        # Extract date (look for "due X", "for X", "on X", etc.)
        date_patterns = [
            r'due\s+([^"]+?)(?:\s+with|\s+$)',
            r'for\s+([^"]+?)(?:\s+with|\s+$)',
            r'on\s+([^"]+?)(?:\s+with|\s+$)',
            r'scheduled\s+for\s+([^"]+?)(?:\s+with|\s+$)',
            r'deadline\s+(?:to|of)?\s+([^"]+?)(?:\s+with|\s+$)'
        ]
        
        for pattern in date_patterns:
            match = re.search(pattern, command)
            if match:
                task_details['date'] = match.group(1).strip()
                break
        
        return task_details