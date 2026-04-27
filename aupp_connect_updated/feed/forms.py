from django import forms
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.models import User
from .models import Profile, Post, Comment

AUPP_DOMAIN = '@aupp.edu.kh'

class SignupForm(UserCreationForm):
    email = forms.EmailField(required=True, widget=forms.EmailInput(attrs={'placeholder': f'yourname{AUPP_DOMAIN}'}))
    display_name = forms.CharField(max_length=60, required=True, widget=forms.TextInput(attrs={'placeholder': 'Your full name'}))

    class Meta:
        model = User
        fields = ('username', 'email', 'display_name', 'password1', 'password2')

    def clean_email(self):
        email = self.cleaned_data['email'].strip().lower()
        if not email.endswith(AUPP_DOMAIN):
            raise forms.ValidationError(f'You must use your {AUPP_DOMAIN} email address.')
        if User.objects.filter(email=email).exists():
            raise forms.ValidationError('An account with this email already exists.')
        return email

    def save(self, commit=True):
        user = super().save(commit=False)
        user.email = self.cleaned_data['email']
        if commit:
            user.save()
            user.profile.display_name = self.cleaned_data['display_name']
            user.profile.save()
        return user

class PostForm(forms.ModelForm):
    class Meta:
        model = Post
        fields = ['content', 'image']
        widgets = {
            'content': forms.Textarea(attrs={'rows': 3, 'placeholder': "What's on your mind? Use #hashtags!", 'maxlength': 1000}),
        }

class CommentForm(forms.ModelForm):
    class Meta:
        model = Comment
        fields = ['content']
        widgets = {'content': forms.TextInput(attrs={'placeholder': 'Write a comment...', 'maxlength': 500})}

class ProfileForm(forms.ModelForm):
    class Meta:
        model = Profile
        fields = ['display_name', 'bio', 'major', 'avatar']
        widgets = {
            'bio': forms.Textarea(attrs={'rows': 3, 'maxlength': 300, 'placeholder': 'Tell others about yourself...'}),
            'major': forms.TextInput(attrs={'placeholder': 'e.g. Computer Science'}),
        }
