from datetime import datetime
from app import db

class Task(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(100), nullable=False)
    status = db.Column(db.String(20), default="Pending")
    priority = db.Column(db.String(10), default="Medium")  # High / Medium / Low
    category = db.Column(db.String(20), default="General")  # Work, Study, etc.
    deadline = db.Column(db.Date, nullable=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    def is_overdue(self):
        if self.deadline:
            return self.deadline < datetime.utcnow().date() and self.status != "Done"
        return False

    def __repr__(self):
        return f"<Task {self.id} - {self.title}>"
