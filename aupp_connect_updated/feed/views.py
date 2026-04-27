from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib.auth import login
from django.contrib import messages
from django.db.models import Q, Count
from django.http import HttpResponseForbidden
from .models import Post, Like, Comment, Profile, Hashtag, Notification
from .forms import SignupForm, PostForm, CommentForm, ProfileForm

def signup(request):
    if request.user.is_authenticated:
        return redirect('feed')
    if request.method == 'POST':
        form = SignupForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(request, f'Welcome to AUPP Connect, {user.profile.display_name}!')
            return redirect('feed')
    else:
        form = SignupForm()
    return render(request, 'registration/signup.html', {'form': form})

@login_required
def feed(request):
    posts = Post.objects.select_related('user__profile').prefetch_related('likes', 'comments', 'hashtags').all()
    trending = Hashtag.objects.annotate(c=Count('posts')).order_by('-c')[:8]
    return render(request, 'feed/feed.html', {
        'posts': posts, 'form': PostForm(), 'comment_form': CommentForm(), 'trending': trending,
    })

@login_required
def create_post(request):
    if request.method == 'POST':
        form = PostForm(request.POST, request.FILES)
        if form.is_valid():
            post = form.save(commit=False)
            post.user = request.user
            post.save()
            form.save_m2m()
            post.extract_hashtags()
            messages.success(request, 'Post created!')
    return redirect('feed')

@login_required
def edit_post(request, pk):
    post = get_object_or_404(Post, pk=pk)
    if post.user != request.user:
        return HttpResponseForbidden()
    if request.method == 'POST':
        form = PostForm(request.POST, request.FILES, instance=post)
        if form.is_valid():
            form.save()
            post.extract_hashtags()
            messages.success(request, 'Post updated!')
            return redirect('feed')
    else:
        form = PostForm(instance=post)
    return render(request, 'feed/edit_post.html', {'form': form, 'post': post})

@login_required
def delete_post(request, pk):
    post = get_object_or_404(Post, pk=pk)
    if post.user != request.user:
        return HttpResponseForbidden()
    if request.method == 'POST':
        post.delete()
        messages.success(request, 'Post deleted.')
    return redirect('feed')

@login_required
def toggle_like(request, pk):
    post = get_object_or_404(Post, pk=pk)
    like, created = Like.objects.get_or_create(user=request.user, post=post)
    if not created:
        like.delete()
    return redirect(request.META.get('HTTP_REFERER', 'feed'))

@login_required
def add_comment(request, pk):
    post = get_object_or_404(Post, pk=pk)
    if request.method == 'POST':
        form = CommentForm(request.POST)
        if form.is_valid():
            c = form.save(commit=False)
            c.user = request.user
            c.post = post
            parent_id = request.POST.get('parent_id')
            if parent_id:
                c.parent_id = parent_id
            c.save()
    return redirect(request.META.get('HTTP_REFERER', 'feed'))

@login_required
def delete_comment(request, pk):
    c = get_object_or_404(Comment, pk=pk)
    if c.user != request.user:
        return HttpResponseForbidden()
    if request.method == 'POST':
        c.delete()
    return redirect(request.META.get('HTTP_REFERER', 'feed'))

@login_required
def profile(request, username):
    profile_user = get_object_or_404(Profile, user__username=username).user
    posts = profile_user.posts.all()
    return render(request, 'feed/profile.html', {'profile_user': profile_user, 'posts': posts})

@login_required
def edit_profile(request):
    if request.method == 'POST':
        form = ProfileForm(request.POST, request.FILES, instance=request.user.profile)
        if form.is_valid():
            form.save()
            messages.success(request, 'Profile updated!')
            return redirect('profile', username=request.user.username)
    else:
        form = ProfileForm(instance=request.user.profile)
    return render(request, 'feed/edit_profile.html', {'form': form})

@login_required
def tag_feed(request, name):
    tag = get_object_or_404(Hashtag, name=name.lower())
    posts = tag.posts.select_related('user__profile').all()
    return render(request, 'feed/tag_feed.html', {'tag': tag, 'posts': posts, 'comment_form': CommentForm()})

@login_required
def notifications(request):
    notes = request.user.notifications.select_related('actor__profile', 'post').all()[:50]
    request.user.notifications.filter(is_read=False).update(is_read=True)
    return render(request, 'feed/notifications.html', {'notes': notes})

@login_required
def search(request):
    q = request.GET.get('q', '').strip()
    posts, users = [], []
    if q:
        posts = Post.objects.filter(content__icontains=q).select_related('user__profile')[:20]
        users = Profile.objects.filter(Q(display_name__icontains=q) | Q(user__username__icontains=q))[:20]
    return render(request, 'feed/search.html', {'q': q, 'posts': posts, 'users': users, 'comment_form': CommentForm()})
