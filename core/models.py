from django.db import models
from django.contrib.auth.models import AbstractUser

# Role-based User Model
class User(AbstractUser):
    is_author = models.BooleanField(default=False)
    is_reviewer = models.BooleanField(default=False)
    is_editor = models.BooleanField(default=False)
    is_admin = models.BooleanField(default=False)

class Author(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, primary_key=True)
    name = models.CharField(max_length=100)
    email = models.EmailField(unique=True)
    def __str__(self):
        return self.name

class Editor(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, primary_key=True)
    name = models.CharField(max_length=100)
    expertise_area = models.CharField(max_length=150)
    def __str__(self):
        return self.name

class Reviewer(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, primary_key=True)
    name = models.CharField(max_length=100)
    expertise_area = models.CharField(max_length=150)
    def __str__(self):
        return self.name

class Publisher(models.Model):
    name = models.CharField(max_length=150)
    address = models.TextField()
    def __str__(self):
        return self.name

class Article(models.Model):
    STATUS_CHOICES = [
        ('Submitted', 'Submitted'),
        ('Under Review', 'Under Review'),
        ('Accepted', 'Accepted'),
        ('REJECTED', 'Rejected'),
        ('Published', 'Published'),
    ]
    title = models.CharField(max_length=255)
    abstract = models.TextField(default="No abstract provided.")
    author = models.ForeignKey(Author, on_delete=models.CASCADE, related_name='submissions')
    editor = models.ForeignKey(Editor, on_delete=models.SET_NULL, null=True, blank=True, related_name='managed_articles')
    publisher = models.ForeignKey(Publisher, on_delete=models.SET_NULL, null=True, blank=True)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='Submitted')
    submission_date = models.DateTimeField(auto_now_add=True)
    pdf_file = models.FileField(upload_to='submissions/')
    def __str__(self):
        return self.title

class Review(models.Model):
    article = models.ForeignKey(Article, on_delete=models.CASCADE, related_name='reviews')
    reviewer = models.ForeignKey(Reviewer, on_delete=models.CASCADE, related_name='assigned_reviews')
    review_date = models.DateTimeField(auto_now_add=True)
    comment = models.TextField()
    rating = models.IntegerField(choices=[(i, str(i)) for i in range(1, 6)])
    def __str__(self):
        return f"Review for {self.article.title} by {self.reviewer.name}"