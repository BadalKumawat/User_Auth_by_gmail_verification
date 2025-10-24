from django.shortcuts import render, redirect
from django.contrib.auth.forms import AuthenticationForm
from .forms import CustomUserCreationForm
from django.contrib.auth import login, logout
from blog.models import Post
from django.shortcuts import render, redirect
from django.contrib.auth.models import User 
from django.contrib.auth.forms import UserCreationForm
from django.contrib.sites.shortcuts import get_current_site
from django.utils.http import urlsafe_base64_encode, urlsafe_base64_decode
from django.utils.encoding import force_bytes, force_str
from django.template.loader import render_to_string
from .tokens import account_activation_token
from django.core.mail import EmailMessage

def signup_view(request):
    if request.method == 'POST':
        form = CustomUserCreationForm(request.POST)
        if form.is_valid():
            user = form.save(commit=False)
            user.is_active=False
            user.email= form.cleaned_data.get('email')
            user.save()

            current_site = get_current_site(request)
            mail_subject = 'Verification Email'
            message = render_to_string('acc_active_email.html', {
                'user': user,
                'domain': current_site.domain,
                'uid': urlsafe_base64_encode(force_bytes(user.pk)),
                'token': account_activation_token.make_token(user),
            }) 
            to_email = form.cleaned_data.get('email')
            email = EmailMessage(mail_subject, message, to=[to_email])
            email.send()
            return render(request, 'email_verification_required.html')
    else:
        form = CustomUserCreationForm()
    return render(request, 'signup.html', {'form': form})


def activate(request, uidb64, token):
    try:
        # Link se user ID ko decode karo
        uid = force_str(urlsafe_base64_decode(uidb64))
        user = User.objects.get(pk=uid) # Default User model use karein
    except(TypeError, ValueError, OverflowError, User.DoesNotExist):
        user = None
    
    # Check karo ki user मौजूद hai aur token valid hai
    if user is not None and account_activation_token.check_token(user, token):
        user.is_active = True # User ko active kar do
        user.save()
        # User ko success page dikhata h 
        return render(request, 'email_verified.html')
    else:
        # Agar link galat hai to error page dikhao
        return render(request, 'invalid_link.html')
    
def login_view(request):
    if request.method == 'POST':
        form = AuthenticationForm(data=request.POST)
        if form.is_valid():
            user = form.get_user()
            login(request, user)
            return redirect('home') 
    else:
        form = AuthenticationForm()
    return render(request, 'login.html', {'form': form})

def logout_view(request):
    if request.method == 'POST':
        logout(request)
        return redirect('home')

def home_view(request):

    all_posts = Post.objects.all()

    context = {
        'posts': all_posts,
    }

    return render(request, 'home.html', context)