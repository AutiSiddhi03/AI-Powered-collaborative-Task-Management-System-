from django.db import models
from django.contrib.auth.models import User
from django.utils import timezone

class Todo(models.Model):
   
    STATUS_CHOICES = [
        ('TODO', 'To Do'),
        ('PROGRESS', 'In Progress'),
        ('REVIEW', 'Review'),
        ('DONE', 'Done'),
    ]
    PRIORITY_CHOICES = [
        ('H','High'),
        ('M', 'Medium'),
        ('L', 'Low'),
    ]
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    assigned_to = models.ForeignKey(User, on_delete=models.CASCADE, related_name="assigned_tasks", null=True, blank=True)
    title = models.CharField(max_length=200)
    description = models.TextField()
    status = models.CharField(
        max_length=10,
        choices=STATUS_CHOICES,
        default='TODO'
    )
    created_at = models.DateTimeField(auto_now_add=True)

    due_date = models.DateTimeField(null=True, blank=True)
    attachment = models.FileField(upload_to='attachments/', null=True, blank=True)
    
    priority = models.CharField(max_length=1, choices=PRIORITY_CHOICES, default='M')
    completed_at = models.DateTimeField(null=True, blank=True)


    @property
    def is_overdue(self):
        return self.due_date and not self.status and self.due_date < timezone.now()


    # @property
    # def is_overdue(self):
    #     return self.due_date and not self.completed and self.due_date < timezone.now()

    def __str__(self):
        return self.title

class Comment(models.Model):
    task = models.ForeignKey('Todo', on_delete=models.CASCADE, related_name='comments')
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    text = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Comment by {self.user.username} on {self.task.title}"