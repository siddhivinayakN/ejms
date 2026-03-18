from django import forms
from django.contrib.auth import get_user_model
from django.contrib.auth.forms import UserCreationForm
from django.core.exceptions import ValidationError
# Change this line at the top of forms.py
from .models import Author, Editor, Reviewer, Article, Review
User = get_user_model() 

class AuthorRegistrationForm(UserCreationForm):
    # 1. Define the choices
    ROLE_CHOICES = [
        ('author', 'Author'),
        ('reviewer', 'Reviewer'),
        ('editor', 'Editor'),
    ]
    
    # 2. Add the role field to the form
    role = forms.ChoiceField(choices=ROLE_CHOICES, required=True, label="Register as")
    
    email = forms.EmailField(max_length=254, required=True)

    class Meta(UserCreationForm.Meta):
        model = User
        # 3. Include 'role' in the fields list
        fields = ("username", "email", "role")

    def clean_email(self):
        email = self.cleaned_data.get('email')
        if User.objects.filter(email=email).exists():
            raise ValidationError("This email is already in use.")
        return email

    def save(self, commit=True):
        user = super().save(commit=False)
        user.email = self.cleaned_data['email']
        
        # 4. Get the role from the form
        selected_role = self.cleaned_data.get('role')
        
        # 5. Set the database flags based on selection
        if selected_role == 'author':
            user.is_author = True
        elif selected_role == 'reviewer':
            user.is_reviewer = True
        elif selected_role == 'editor':
            user.is_editor = True

        if commit:
            user.save()
            
            # 6. Create the specific Profile record in the database
            if selected_role == 'author':
                Author.objects.create(user=user, name=user.username, email=user.email)
            elif selected_role == 'reviewer':
                # Note: Expertise area is required by your model, so we give a default
                Reviewer.objects.create(user=user, name=user.username, expertise_area="General")
            elif selected_role == 'editor':
                Editor.objects.create(user=user, name=user.username, expertise_area="General")
                
        return user

class ArticleSubmissionForm(forms.ModelForm):
    class Meta:
        model = Article
        fields = ['title', 'abstract', 'pdf_file'] 

class ReviewSubmissionForm(forms.ModelForm):
    class Meta:
        model = Review
        fields = ['rating', 'comment']
        widgets = {
            'comment': forms.Textarea(attrs={'rows': 4, 'style': 'width: 100%; padding: 8px;'}),
        }