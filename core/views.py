from django.contrib.auth.decorators import login_required
from .forms import AuthorRegistrationForm, ArticleSubmissionForm
from .models import Article
from django.shortcuts import render, redirect
from django.contrib.auth import login, authenticate, logout
from django.contrib.auth.forms import AuthenticationForm
from .forms import AuthorRegistrationForm
from .models import Article, Review
from .forms import AuthorRegistrationForm, ArticleSubmissionForm, ReviewSubmissionForm

def home(request):
    return render(request, 'home.html')

def register_user(request):
    if request.method == 'POST':
        form = AuthorRegistrationForm(request.POST)
        if form.is_valid():
            user = form.save()
            # login(request, user)  <-- DELETE OR COMMENT OUT THIS LINE
            
            # Redirect to the login page instead of 'home'
            return redirect('login') 
    else:
        form = AuthorRegistrationForm()
    return render(request, 'register.html', {'form': form})

def login_user(request):
    if request.method == 'POST':
        form = AuthenticationForm(request, data=request.POST)
        if form.is_valid():
            username = form.cleaned_data.get('username')
            password = form.cleaned_data.get('password')
            user = authenticate(username=username, password=password)
            if user is not None:
                login(request, user)
                return redirect('home')
    else:
        form = AuthenticationForm()
    return render(request, 'login.html', {'form': form})

def logout_user(request):
    logout(request)
    return redirect('home')

@login_required
def author_dashboard(request):
    # --- FOOLPROOF FIX: Automatically upgrade the user to an Author ---
    if not request.user.is_author:
        request.user.is_author = True
        request.user.save()
        
    # Automatically create the Author profile in the database if it's missing
    if not hasattr(request.user, 'author'):
        from .models import Author
        Author.objects.create(user=request.user, name=request.user.username, email=request.user.email)
    # ------------------------------------------------------------------

    author_profile = request.user.author
    
    # Handle the file upload
    if request.method == 'POST':
        form = ArticleSubmissionForm(request.POST, request.FILES)
        if form.is_valid():
            article = form.save(commit=False)
            article.author = author_profile
            article.save()
            return redirect('author_dashboard')
    else:
        form = ArticleSubmissionForm()
        
    # Get all articles submitted by this author
    my_articles = Article.objects.filter(author=author_profile).order_by('-submission_date')
    
    context = {
        'form': form,
        'my_articles': my_articles,
    }
    return render(request, 'dashboard/author_dashboard.html', context)
@login_required
def editor_dashboard(request):
    # Let 'sid' in regardless of flags
    if not request.user.is_editor and not request.user.username == 'sid':
        return redirect('home')
    

    # Handle status updates
    if request.method == 'POST':
        article_id = request.POST.get('article_id')
        new_status = request.POST.get('status')
        
        if article_id and new_status:
            article = Article.objects.get(id=article_id)
            article.status = new_status
            article.save()
        return redirect('editor_dashboard')

    # Fetch all submitted articles
    all_articles = Article.objects.select_related('author').all().order_by('-submission_date')
    
    context = {
        'articles': all_articles,
        'status_choices': Article.STATUS_CHOICES,
    }
    return render(request, 'dashboard/editor_dashboard.html', context)

@login_required
def reviewer_dashboard(request):
    # 1. Access Check: Allow if they are a reviewer OR if they are 'sid'
    if not request.user.is_reviewer and not request.user.username == 'sid':
        return redirect('home')

    # 2. AUTO-CREATE PROFILE: If they are a reviewer but don't have a profile yet
    if not hasattr(request.user, 'reviewer'):
        from .models import Reviewer
        Reviewer.objects.create(
            user=request.user, 
            name=request.user.username, 
            expertise_area="General"
        )

    # 3. Get the profile safely
    reviewer_profile = request.user.reviewer

    # 4. Handle review submission (POST)
    if request.method == 'POST':
        review_id = request.POST.get('review_id')
        try:
            review_instance = Review.objects.get(id=review_id, reviewer=reviewer_profile)
            form = ReviewSubmissionForm(request.POST, instance=review_instance)
            if form.is_valid():
                form.save()
                return redirect('reviewer_dashboard')
        except Review.DoesNotExist:
            pass # Or handle the error

    # 5. Fetch reviews assigned to this specific person
    assigned_reviews = Review.objects.filter(reviewer=reviewer_profile).order_by('-review_date')
    
    context = {
        'assigned_reviews': assigned_reviews,
        'form': ReviewSubmissionForm(),
    }
    return render(request, 'dashboard/reviewer_dashboard.html', context)
def browse_journals(request):
    # Get the search query from the URL if it exists
    query = request.GET.get('q', '')
    
    # Filter by 'Published' status, and optionally by search query
    if query:
        published_articles = Article.objects.filter(status='Published', title__icontains=query).order_by('-submission_date')
    else:
        published_articles = Article.objects.filter(status='Published').order_by('-submission_date')
        
    context = {
        'articles': published_articles,
        'query': query,
    }
    return render(request, 'articles/browse.html', context)