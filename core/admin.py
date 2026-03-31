from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from .models import User, Author, Editor, Reviewer, Publisher, Article, Review

# Register custom User model
admin.site.register(User, UserAdmin)

# Register rest of the EJMS models
admin.site.register(Author)
admin.site.register(Editor)
admin.site.register(Reviewer)
admin.site.register(Publisher)
admin.site.register(Article)
admin.site.register(Review)

admin.site.site_header = "E-Journals Management System Admin"
admin.site.site_title = "EJMS Admin Portal"
admin.site.index_title = "Welcome to the EJMS Backend"