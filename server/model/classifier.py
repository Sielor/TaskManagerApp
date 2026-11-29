from typing import Optional
from model import model_training
import re
import datetime
import logging
logger = logging.getLogger(__name__)

class Classifier:

    def __init__(self, train:bool = False):
        if (train):
            self.model = model_training.start_training()
        else:
            self.model = model_training.load_model()
        logger.info(f"[{datetime.datetime.now()}] Classifier Initialized")

    
    def preprocess_text(self, text:str):
        """Simple text preprocessing function."""
        # Convert to lowercase
        text = text.lower()
        # Remove special characters
        text = re.sub(r'[^\w\s]', ' ', text)
        # Remove extra spaces
        text = re.sub(r'\s+', ' ', text).strip()
        return text

    def extract_card_details(self, command):
        """
        Extract title, text, and date from a card command using enhanced regex patterns.
        """
        details = {
            'title': None,
            'text': None,
            'date': None,
            'new_title': None
        }
        
        # Extract title using various patterns
        title_patterns = [
            r'(?:card|titled|called)\s+(?:named|titled|called)?\s*["\']?([^"\']+?)["\']?(?=\s+(?:with|due|for|to|by|on|at|scheduled)|\s*$)',
            r'(?:card|titled|called)\s+([A-Z][a-zA-Z0-9\s]+?)(?=\s+(?:with|due|for|to|by|on|at|scheduled)|\s*$)',
            r'create\s+([A-Z][a-zA-Z0-9\s]+?)(?=\s+(?:with|due|for|to|by|on|at|scheduled)|\s*$)',
            r'update\s+([A-Z][a-zA-Z0-9\s]+?)(?=\s+(?:with|due|for|to|by|on|at|scheduled)|\s*$)',
            r'delete\s+([A-Z][a-zA-Z0-9\s]+?)(?=\s+(?:with|due|for|to|by|on|at|scheduled)|\s*$)',
            r'edit\s+([A-Z][a-zA-Z0-9\s]+?)(?=\s+(?:with|due|for|to|by|on|at|scheduled)|\s*$)',
            r'add(?:\s+(?:new|a))?\s+card\s+([A-Z][a-zA-Z0-9\s]+?)(?=\s+(?:with|due|for|to|by|on|at|scheduled)|\s*$)'
        ]
        
        for pattern in title_patterns:
            match = re.search(pattern, command)
            if match:
                title = match.group(1).strip()
                if not title.lower().startswith(('card', 'titled', 'called', 'create', 'update', 'delete', 'edit', 'with', 'due', 'for')):
                    details['title'] = title
                    break
        
        # Fallback title extraction for simpler commands
        if details['title'] is None:
            simple_title_patterns = [
                r'(?:card|task)\s+([A-Z][a-zA-Z0-9\s]+)',
                r'(?:create|add|make|start)\s+(?:a\s+)?(?:new\s+)?(?:card\s+)?([A-Z][a-zA-Z0-9\s]+)',
                r'(?:update|edit|modify|change|revise)\s+(?:card\s+)?([A-Z][a-zA-Z0-9\s]+)',
                r'(?:delete|remove|erase)\s+(?:card\s+)?([A-Z][a-zA-Z0-9\s]+)'
            ]
            
            for pattern in simple_title_patterns:
                match = re.search(pattern, command)
                if match:
                    title = match.group(1).strip()
                    details['title'] = title
                    break
        
        # Extract new title for edit commands
        new_title_patterns = [
            r'(?:to|as)\s+([A-Z][a-zA-Z0-9\s]+)(?=\s+(?:with|due|for|by|on|at)|\s*$)',
            r'(?:to|as)\s+["\']([^"\']+)["\']',
            r'(?:rename|change)(?:\s+card)?\s+(?:[A-Z][a-zA-Z0-9\s]+)\s+(?:to|as)\s+([A-Z][a-zA-Z0-9\s]+)'
        ]
        
        for pattern in new_title_patterns:
            match = re.search(pattern, command)
            if match:
                details['new_title'] = match.group(1).strip()
                break
        
        # Extract text content with improved patterns
        text_patterns = [
            r'with\s+text\s+["\']?([^"\']+?)(?:["\']|\s+(?:for|due|on|by|at)|\s*$)',
            r'with\s+description\s+["\']?([^"\']+?)(?:["\']|\s+(?:for|due|on|by|at)|\s*$)',
            r'with\s+details\s+["\']?([^"\']+?)(?:["\']|\s+(?:for|due|on|by|at)|\s*$)',
            r'with\s+notes\s+["\']?([^"\']+?)(?:["\']|\s+(?:for|due|on|by|at)|\s*$)',
            r'description\s+["\']?([^"\']+?)(?:["\']|\s+(?:for|due|on|by|at)|\s*$)',
            r'details\s+["\']?([^"\']+?)(?:["\']|\s+(?:for|due|on|by|at)|\s*$)',
            r'notes\s+["\']?([^"\']+?)(?:["\']|\s+(?:for|due|on|by|at)|\s*$)',
            r'text\s+to\s+["\']?([^"\']+?)(?:["\']|\s+(?:for|due|on|by|at)|\s*$)',
            r'text\s+["\']?([^"\']+?)(?:["\']|\s+(?:for|due|on|by|at)|\s*$)'
        ]
        
        for pattern in text_patterns:
            match = re.search(pattern, command)
            if match:
                details['text'] = match.group(1).strip()
                break
        
        # Comprehensive date extraction with expanded patterns
        date_patterns = [
            # Relative dates
            r'(?:for|due|on|by|at|deadline)\s+(?:is\s+)?(?:the\s+)?(?:date\s+)?(?:of\s+)?today',
            r'(?:for|due|on|by|at|deadline)\s+(?:is\s+)?(?:the\s+)?(?:date\s+)?(?:of\s+)?tomorrow',
            r'(?:for|due|on|by|at|deadline)\s+(?:is\s+)?(?:the\s+)?(?:date\s+)?(?:of\s+)?next\s+([a-zA-Z]+)',
            r'(?:for|due|on|by|at|deadline)\s+(?:is\s+)?(?:the\s+)?(?:date\s+)?(?:of\s+)?this\s+([a-zA-Z]+)',
            r'(?:for|due|on|by|at|deadline)\s+(?:is\s+)?(?:the\s+)?(?:date\s+)?(?:of\s+)?in\s+(\d+)\s+([a-zA-Z]+)',
            
            # Specific dates with months and days
            r'(?:for|due|on|by|at|deadline)\s+(?:is\s+)?(?:the\s+)?(?:date\s+)?(?:of\s+)?([a-zA-Z]+\s+\d+(?:st|nd|rd|th)?(?:\s*,?\s*\d{4})?)',
            r'(?:for|due|on|by|at|deadline)\s+(?:is\s+)?(?:the\s+)?(?:date\s+)?(?:of\s+)?(\d+(?:st|nd|rd|th)?\s+(?:of\s+)?[a-zA-Z]+(?:\s*,?\s*\d{4})?)',
            r'(?:for|due|on|by|at|deadline)\s+(?:is\s+)?(?:the\s+)?(?:date\s+)?(?:of\s+)?(\d{1,2}[/-]\d{1,2}(?:[/-]\d{2,4})?)',
            
            # Times
            r'(?:for|due|on|by|at|deadline)\s+(?:is\s+)?(?:the\s+)?(?:time\s+)?(?:of\s+)?(\d{1,2}(?::\d{2})?\s*(?:am|pm|AM|PM)?)',
            r'(?:for|due|on|by|at|deadline)\s+(?:is\s+)?(?:the\s+)?(?:time\s+)?(?:of\s+)?(morning|afternoon|evening|noon|midnight)',
            
            # General periods and events
            r'(?:for|due|on|by|at|deadline)\s+(?:is\s+)?(?:the\s+)?(?:date\s+)?(?:of\s+)?(end of [a-zA-Z]+)',
            r'(?:for|due|on|by|at|deadline)\s+(?:is\s+)?(?:the\s+)?(?:date\s+)?(?:of\s+)?(beginning of [a-zA-Z]+)',
            r'(?:for|due|on|by|at|deadline)\s+(?:is\s+)?(?:the\s+)?(?:date\s+)?(?:of\s+)?(after [a-zA-Z]+)',
            r'(?:for|due|on|by|at|deadline)\s+(?:is\s+)?(?:the\s+)?(?:date\s+)?(?:of\s+)?(before [a-zA-Z]+)',
            
            # Catch-all patterns
            r'(?:for|due|on|by|at|deadline)\s+(?:is\s+)?(?:the\s+)?(?:date\s+)?(?:of\s+)?([a-zA-Z0-9\s,]+(?:st|nd|rd|th)?)'
        ]
        
        for pattern in date_patterns:
            match = re.search(pattern, command.lower())
            if match:
                # Some patterns have capture groups, others don't
                if match.lastindex:
                    details['date'] = match.group(match.lastindex).strip()
                else:
                    # Extract the date part from the matched text
                    parts = re.split(r'(?:for|due|on|by|at|deadline)\s+(?:is\s+)?(?:the\s+)?(?:date\s+)?(?:of\s+)?', match.group(0))
                    if len(parts) > 1:
                        details['date'] = parts[1].strip()
                    else:
                        date_words = ['today', 'tomorrow', 'next', 'this', 'end', 'morning', 'afternoon', 'evening', 'until']
                        for word in date_words:
                            if word in match.group(0):
                                details['date'] = match.group(0).split(word)[1].strip() if len(match.group(0).split(word)) > 1 else word
                                break
                break
        
        # Another pass at date extraction with simpler patterns if nothing was found
        if details['date'] is None:
            simple_date_patterns = [
                r'for\s+([a-zA-Z0-9\s,]+(?:st|nd|rd|th)?)',
                r'due\s+([a-zA-Z0-9\s,]+(?:st|nd|rd|th)?)',
                r'on\s+([a-zA-Z0-9\s,]+(?:st|nd|rd|th)?)',
                r'by\s+([a-zA-Z0-9\s,]+(?:st|nd|rd|th)?)',
                r'at\s+([a-zA-Z0-9\s,]+(?:st|nd|rd|th)?)',
                r'to\s+([a-zA-Z0-9\s,]+(?:st|nd|rd|th)?)'
            ]
            
            for pattern in simple_date_patterns:
                match = re.search(pattern, command)
                if match:
                    date_text = match.group(1).strip()
                    # Make sure it's not part of the new title or other text
                    if details['new_title'] != date_text and (details['text'] is None or date_text not in details['text']):
                        details['date'] = date_text
                        break
        
        return details

    def process_command(self, command:str) -> Optional[dict]:
        """
        Process a user command, classify its type, and extract card details.
        
        Args:
            command (str): The user input command            
        Returns:
            dict: Contains command category and extracted card details
        """
        # Preprocess the command
        processed_command = self.preprocess_text(text=command)
        
        # Classify the command
        category = self.model.predict([processed_command])[0]
        
        # Extract details
        details = self.extract_card_details(command=command)

        today = datetime.datetime.now().replace(hour=0, minute=0, second=0, microsecond=0)
        details['date'] = None
        
        # Return the classification and details
        return {
            'category': category,
            'title': details['title'],
            'description': details['text'],
            'due_date': details['date'],
            'new_title': details['new_title']
        }
    