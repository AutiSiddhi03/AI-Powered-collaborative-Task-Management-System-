from datetime import date

def days_until_due(due_date):
    return (due_date - date.today()).days

def build_priority_text(title, description):
    return f"{title} {description}"

def priority_to_number(priority):
    mapping = {"LOW": 0, "MEDIUM": 1, "HIGH": 2}
    return mapping.get(priority.upper(), 1)
