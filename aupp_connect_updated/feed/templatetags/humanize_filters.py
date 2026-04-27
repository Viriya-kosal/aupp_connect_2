from django import template
from django.utils import timezone
from django.utils.safestring import mark_safe
from django.utils.html import escape
import re

register = template.Library()

@register.filter
def time_ago(value):
    if not value:
        return ''
    delta = timezone.now() - value
    s = int(delta.total_seconds())
    if s < 60: return 'just now'
    if s < 3600: return f'{s // 60}m ago'
    if s < 86400: return f'{s // 3600}h ago'
    if s < 604800: return f'{s // 86400}d ago'
    return value.strftime('%b %d, %Y')

@register.filter
def linkify_hashtags(text):
    escaped = escape(text)
    result = re.sub(r'#(\w+)', r'<a href="/tag/\1/" class="hashtag">#\1</a>', escaped)
    return mark_safe(result)

@register.filter
def get_users(likes):
    return [l.user for l in likes]
