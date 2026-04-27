#AUPP Connect (v2)

Enhanced social network for American University of Phnom Penh students.
Built with **Django (Python)**, **HTML**, **CSS**, and **SQLite**.

-**Profile pictures & bios** — upload an avatar, add your major
-**Notifications** — get notified when someone likes or comments
-**Hashtags** — type `#CompSci` and it becomes a clickable tag
-**Edit & delete** your own posts and comments
-**"Time ago" timestamps** — "2h ago" instead of raw dates
-**Dark mode toggle** (saved per browser)
-**Search** posts and people
-**Trending hashtags** sidebar

##How to run

### 1. Setup
```bash
python -m venv venv
source venv/bin/activate    # Windows: venv\Scripts\activate
pip install -r requirements.txt
```

### 2. Initialize database
```bash
python manage.py migrate
python manage.py createsuperuser   # optional, for admin panel
```

### 3. Run
```bash
python manage.py runserver
```

Open http://127.0.0.1:8000

## 📁 Project structure

```
aupp_connect/
├── aupp_connect/        # Django project config (settings, urls)
├── feed/                # Main app
│   ├── models.py        # Profile, Post, Like, Comment, Hashtag, Notification
│   ├── views.py         # All page logic
│   ├── forms.py         # Signup, Post, Comment, Profile forms (with @aupp.edu.kh check)
│   ├── signals.py       # Auto-create profile, parse hashtags, send notifications
│   ├── urls.py          # URL routing
│   ├── templatetags/    # Custom filters: time_ago, linkify_hashtags
│   └── context_processors.py  # Inject unread notification count globally
├── templates/           # HTML templates with template inheritance
│   ├── base.html        # Layout + navbar + dark-mode toggle
│   ├── _post_card.html  # Reusable post component
│   ├── feed/            # Feed pages (feed, profile, notifications, search…)
│   └── registration/    # Login + signup
├── static/css/style.css # Custom CSS with light/dark theme variables
├── media/               # User uploads (avatars, post images) — auto-created
├── manage.py
└── requirements.txt
```

##Auth rules

- Only `@aupp.edu.kh` emails can sign up (validated in `forms.py`)
- Passwords hashed with PBKDF2 (Django default)
- CSRF tokens on all forms
- Login required for all pages except login/signup

##Python concepts demonstrated

- **OOP & Inheritance** — Django models, ModelForm subclassing
- **Decorators** — `@login_required`, `@receiver` (signals), `@register.filter`
- **Signals** (observer pattern) — auto-create profile, send notifications
- **Regex** — extracting `#hashtags` from post content
- **Custom template filters** — `time_ago`, `linkify_hashtags`
- **Context processors** — inject notification count into every template
- **ORM relationships** — ForeignKey, ManyToMany, OneToOne, self-reference (nested replies)
- **File uploads** — Pillow for image handling
- **Self-referential models** — comments can have parent comments (nested replies)
