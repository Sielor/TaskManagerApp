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

def generate_task_commands():
    """Generate a comprehensive dataset of task-related commands with title, text, and date attributes."""
    
    # Sample task titles
    task_titles = [
        "Meeting with team", "Project review", "Client presentation", "Weekly report", 
        "Budget planning", "Research proposal", "Marketing strategy", "Product launch",
        "Website redesign", "Content calendar", "Email campaign", "Data analysis",
        "User testing", "Performance review", "Training session", "Customer feedback",
        "Code review", "Bug fixing", "Feature development", "Documentation",
        "Sales forecast", "Inventory check", "Expense report", "Team building"
    ]
    
    # Sample dates (formats and relative dates)
    date_formats = [
        "tomorrow", "today", "next week", "next monday", "in two days",
        "on friday", "may 15th", "next month", "this weekend", "in 3 days",
        "june 1st", "end of month", "by tuesday", "before wednesday",
        "after lunch", "morning", "afternoon", "evening", "at 3pm", "at noon",
        "14/07", "December 1st"
    ]
    
    # CREATE commands
    create_commands = []
    create_templates = [
        "create a task titled {title}",
        "add new task {title}",
        "create task {title} with text {text}",
        "create task {title} for {date}",
        "add task {title} due {date}",
        "new task {title}",
        "make a task called {title}",
        "create {title} task with details {text}",
        "add {title} to my tasks",
        "create task {title} scheduled for {date}",
        "add a new task {title} with description {text}",
        "create task {title} with notes {text} for {date}",
        "start tracking {title}",
        "begin task {title}",
        "initiate a new task named {title}",
        "set up task {title} for {date}",
        "establish task {title} with {text}",
        "record task {title}",
        "log a new task {title} due {date}",
        "make {title} a task with details {text}"
    ]
    
    # EDIT commands
    edit_commands = []
    edit_templates = [
        "edit task {title}",
        "update task {title}",
        "change task {title} text to {text}",
        "modify task {title}",
        "revise the details of task {title}",
        "update {title} with new text {text}",
        "change the date of task {title} to {date}",
        "edit due date for {title} to {date}",
        "reschedule task {title} to {date}",
        "update task {title} deadline",
        "edit description of {title} task",
        "modify title of task {title} to {new_title}",
        "change {title} details",
        "update text for task {title}",
        "revise task {title} description to {text}",
        "edit task {title} deadline to {date}",
        "rename task {title} to {new_title}",
        "adjust the date of {title} to {date}",
        "update task {title} with {text} and due date {date}",
        "amend task {title} details"
    ]
    
    # DELETE commands
    delete_commands = []
    delete_templates = [
        "delete task {title}",
        "remove task {title}",
        "erase task {title}",
        "get rid of task {title}",
        "trash task {title}",
        "delete {title} from my tasks",
        "remove {title} task completely",
        "permanently delete task {title}",
        "erase all details of task {title}",
        "remove task {title} from the system",
        "delete {title} and all associated data",
        "trash the {title} task",
        "eliminate task {title}",
        "purge task {title} from database",
        "cancel task {title}",
        "remove {title} from schedule",
        "delete task {title} due on {date}",
        "remove the task titled {title}",
        "erase {title} from my task list",
        "discard task {title}"
    ]
    
    # Generate actual commands by filling in the templates
    all_commands = []
    categories = []
    
    # Function to fill a template with random values
    def fill_template(template):
        title = random.choice(task_titles)
        new_title = random.choice([t for t in task_titles if t != title])
        text = f"This is information about the {title.lower()}"
        date = random.choice(date_formats)
        
        # Replace placeholders with actual values
        filled = template.replace("{title}", title)
        filled = filled.replace("{new_title}", new_title)
        filled = filled.replace("{text}", text)
        filled = filled.replace("{date}", date)
        
        return filled
    
    # Generate CREATE commands
    for template in create_templates:
        for _ in range(5):  # Generate 5 variations of each template
            cmd = fill_template(template)
            all_commands.append(cmd)
            categories.append("create")
    
    # Generate EDIT commands
    for template in edit_templates:
        for _ in range(5):  # Generate 5 variations of each template
            cmd = fill_template(template)
            all_commands.append(cmd)
            categories.append("edit")
    
    # Generate DELETE commands
    for template in delete_templates:
        for _ in range(5):  # Generate 5 variations of each template
            cmd = fill_template(template)
            all_commands.append(cmd)
            categories.append("delete")
    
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

def train_task_classifier(data):
    """Train a text classifier on the given data."""
    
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
    print("Model Evaluation:")
    print(classification_report(y_test, y_pred))
    
    # Show confusion matrix
    cm = confusion_matrix(y_test, y_pred)
    print("\nConfusion Matrix:")
    print(cm)
    
    return pipeline, X_test, y_test

def save_model(model, filename=r'/server/model/task_command_classifier.joblib'):
    """Save the trained model to a file."""
    joblib.dump(model, filename)
    print(f"Model saved as {filename}")

def load_model(filename=r'/server/model/task_command_classifier.joblib'):
    """Load a trained model from a file."""
    return joblib.load(filename)

def start_training():
    # Generate sample data
    data = generate_task_commands()
    print(f"Generated {len(data)} sample commands")
    
    # Display some example commands from each category
    print("\nSample CREATE commands:")
    print(data[data['category'] == 'create']['command'].head(3).to_string())
    
    print("\nSample EDIT commands:")
    print(data[data['category'] == 'edit']['command'].head(3).to_string())
    
    print("\nSample DELETE commands:")
    print(data[data['category'] == 'delete']['command'].head(3).to_string())
    
    # Train the classifier
    model, X_test, y_test = train_task_classifier(data)
    
    # Save the model
    save_model(model)