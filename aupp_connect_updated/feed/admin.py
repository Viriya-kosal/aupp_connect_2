from django.contrib import admin
from .models import Profile, Post, Like, Comment, Hashtag, Notification

admin.site.register([Profile, Post, Like, Comment, Hashtag, Notification])
