import pandas as pd
import numpy as np
from sklearn.model_selection import train_test_split
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import Pipeline
from sklearn.metrics import classification_report, confusion_matrix
import joblib
import re
import random
from datetime import datetime, timedelta
import os
import logging
logger = logging.getLogger(__name__)

def generate_card_commands():
    """Generate a comprehensive dataset of card-related commands with title, text, and date attributes."""
    
    # Sample card titles
    card_titles = [
        "Quarterly Report", "Project Milestone", "Customer Feedback", "Design Mockup", 
        "Feature Request", "Bug Report", "Sales Figures", "Meeting Notes", 
        "Competitor Analysis", "Marketing Campaign", "Product Roadmap", "Employee Evaluation",
        "Research Findings", "Budget Proposal", "System Architecture", "User Stories",
        "Risk Assessment", "Technical Documentation", "Business Requirements", "Test Results",
        "Strategic Plan", "Market Analysis", "Sprint Review", "Stakeholder Update"
    ]
    
    # Sample card texts
    card_texts = [
        "Contains key metrics and performance indicators",
        "Outlines main achievements and next steps",
        "Summarizes user experience and suggestions",
        "Visual representation of the proposed design",
        "Detailed specification for new functionality",
        "Description of the issue and steps to reproduce",
        "Breakdown of revenue streams and targets",
        "Summary of discussion points and action items",
        "Overview of market positions and strategies",
        "Timeline and expected outcomes of promotion",
        "Future development priorities and timelines",
        "Assessment of performance and goals",
        "Key findings from recent investigation",
        "Financial plan and resource allocation",
        "Overview of component relationships",
        "End-user requirements in narrative format",
        "Identification of potential issues and mitigations",
        "Detailed explanation of system functionality",
        "Formal documentation of project needs",
        "Outcomes from quality assurance process"
    ]
    
    # Sample dates (formats and relative dates)
    date_formats = [
        "tomorrow", "today", "next week", "next monday", "in two days",
        "on friday", "may 15th", "next month", "this weekend", "in 3 days",
        "june 1st", "end of month", "by tuesday", "before wednesday",
        "after lunch", "morning", "afternoon", "evening", "at 3pm", "at noon",
        "14/07", "December 1st", "next quarter", "by end of year", "May 12nd",
        "July 14th", "June 4th", "4th of October", "9th of September"
    ]
    
    # CREATE commands
    create_templates = [
        "create a card titled {title}",
        "add new card {title}",
        "create card {title} with text {text}",
        "create card {title} for {date}",
        "add card {title} due {date}",
        "new card {title}",
        "make a card called {title}",
        "create {title} card with details {text}",
        "add {title} to my cards",
        "create card {title} scheduled for {date}",
        "add a new card {title} with description {text}",
        "create card {title} with notes {text} for {date}",
        "start card {title}",
        "create new card named {title}",
        "generate card {title} for {date}",
        "set up card {title} with {text}",
        "establish card {title} due {date}",
        "create a new card for {title} with text {text}",
        "log a new card {title} due {date}",
        "make {title} a card with details {text}"
        "create a card named {title}"
        "card named {title}"
        "add a card with the name {title}"
        "make a new card named {title}"
    ]
    
    # EDIT commands
    edit_templates = [
        "edit card {title}",
        "update card {title}",
        "change card {title} text to {text}",
        "modify card {title}",
        "revise the details of card {title}",
        "update {title} with new text {text}",
        "change the date of card {title} to {date}",
        "edit due date for {title} to {date}",
        "reschedule card {title} to {date}",
        "update card {title} deadline",
        "edit description of {title} card",
        "modify title of card {title} to {new_title}",
        "change {title} details",
        "update text for card {title}",
        "revise card {title} description to {text}",
        "edit card {title} deadline to {date}",
        "rename card {title} to {new_title}",
        "adjust the date of {title} to {date}",
        "update card {title} with {text} and due date {date}",
        "amend card {title} details"
    ]
    
    # DELETE commands
    delete_templates = [
        "delete card {title}",
        "remove card {title}",
        "erase card {title}",
        "get rid of card {title}",
        "trash card {title}",
        "delete {title} from my cards",
        "remove {title} card completely",
        "permanently delete card {title}",
        "erase all details of card {title}",
        "remove card {title} from the system",
        "delete {title} and all associated data",
        "trash the {title} card",
        "eliminate card {title}",
        "purge card {title} from database",
        "cancel card {title}",
        "remove {title} from board",
        "delete card {title} due on {date}",
        "remove the card titled {title}",
        "erase {title} from my card list",
        "discard card {title}"
    ]
    
    # Generate actual commands by filling in the templates
    all_commands = []
    categories = []
    
    # Function to fill a template with random values
    def fill_template(template):
        title = random.choice(card_titles)
        new_title = random.choice([t for t in card_titles if t != title])
        text = random.choice(card_texts)
        date = random.choice(date_formats)
        
        # Replace placeholders with actual values
        filled = template.replace("{title}", title)
        filled = filled.replace("{new_title}", new_title)
        filled = filled.replace("{text}", text)
        filled = filled.replace("{date}", date)
        
        return filled
    
    # Generate commands for each category
    for template_list, category in zip(
        [create_templates, edit_templates, delete_templates],
        ["create", "edit", "delete"]
    ):
        for template in template_list:
            for _ in range(5):  # Generate 5 variations of each template
                cmd = fill_template(template)
                all_commands.append(cmd)
                categories.append(category)
    
    # Create a DataFrame
    data = pd.DataFrame({
        'command': all_commands,
        'category': categories
    })
    
    # Shuffle the data
    return data.sample(frac=1, random_state=42).reset_index(drop=True)

def preprocess_text(text):
    """Simple text preprocessing function."""
    # Convert to lowercase
    text = text.lower()
    # Remove special characters
    text = re.sub(r'[^\w\s]', ' ', text)
    # Remove extra spaces
    text = re.sub(r'\s+', ' ', text).strip()
    return text

def train_card_classifier(data):
    """Train a text classifier on the given data."""
    
    logger.info(f"[{datetime.now()}] Started training model")

    # Preprocess commands
    data['processed_command'] = data['command'].apply(preprocess_text)
    
    # Split into training and testing sets
    X_train, X_test, y_train, y_test = train_test_split(
        data['processed_command'], 
        data['category'], 
        test_size=0.2, 
        random_state=42
    )
    
    # Create a pipeline with TF-IDF vectorizer and Logistic Regression classifier
    pipeline = Pipeline([
        ('tfidf', TfidfVectorizer(ngram_range=(1, 3))),  # Use 1-3 n-grams for better context
        ('classifier', LogisticRegression(max_iter=1000, random_state=42, C=10))  # Adjust C for regularization
    ])
    
    # Train the model
    pipeline.fit(X_train, y_train)
    
    # Evaluate on test set
    y_pred = pipeline.predict(X_test)
    logger.info(f"[{datetime.now()}] Model Evaluation:")
    logger.info(classification_report(y_test, y_pred))
    
    # Show confusion matrix
    cm = confusion_matrix(y_test, y_pred)
    logger.info(f"\n[{datetime.now()}] Confusion Matrix:")
    logger.info(cm)
    
    logger.info(f"[{datetime.now()}] finished training model")
    return pipeline, X_test, y_test

def save_model(model, filename=os.getcwd() + "//server//model//command_classifier.joblib"):
    """Save the trained model to a file."""
    joblib.dump(model, filename)
    logger.info(f"[{datetime.now()}] Model saved as {filename}")

def load_model(filename=os.getcwd() + "//server//model//command_classifier.joblib"):
    """Load a trained model from a file."""
    return joblib.load(filename)

def start_training():
    """Train and save the card command classifier model."""
    # Generate sample data
    data = generate_card_commands()

    # Train the classifier
    model, X_test, y_test = train_card_classifier(data)
    
    # Save the model
    save_model(model)
    
    return model
