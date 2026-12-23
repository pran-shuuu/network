from django.contrib.auth import authenticate, login, logout
from django.db import IntegrityError
from django.http import HttpResponse, HttpResponseRedirect
from django.shortcuts import render, get_object_or_404
from django.urls import reverse

from .models import User, Post


def index(request):
    posts = Post.objects.order_by("-created_at")

    if request.method == "POST" and request.user.is_authenticated:
        content = (request.POST.get("content") or "").strip()
        if content:
            Post.objects.create(author=request.user, content=content)
        return HttpResponseRedirect(reverse("index"))
    
    return render(request, "network/index.html", {"posts": posts})


def login_view(request):
    if request.method == "POST":

        # Attempt to sign user in
        username = request.POST["username"]
        password = request.POST["password"]
        user = authenticate(request, username=username, password=password)

        # Check if authentication successful
        if user is not None:
            login(request, user)
            return HttpResponseRedirect(reverse("index"))
        else:
            return render(request, "network/login.html", {
                "message": "Invalid username and/or password."
            })
    else:
        return render(request, "network/login.html")


def logout_view(request):
    logout(request)
    return HttpResponseRedirect(reverse("index"))


def register(request):
    if request.method == "POST":
        username = request.POST["username"]
        email = request.POST["email"]

        # Ensure password matches confirmation
        password = request.POST["password"]
        confirmation = request.POST["confirmation"]
        if password != confirmation:
            return render(request, "network/register.html", {
                "message": "Passwords must match."
            })

        # Attempt to create new user
        try:
            user = User.objects.create_user(username, email, password)
            user.save()
        except IntegrityError:
            return render(request, "network/register.html", {
                "message": "Username already taken."
            })
        login(request, user)
        return HttpResponseRedirect(reverse("index"))
    else:
        return render(request, "network/register.html")


def profile(request, username):
    p_user = get_object_or_404(User, username=username)

    if request.method == "POST":
        if request.user.is_authenticated and request.user != p_user:
            if request.user.following.filter(pk=p_user.pk).exists():
                request.user.following.remove(p_user)
            else:
                request.user.following.add(p_user)
        return HttpResponseRedirect(reverse("profile", args=[p_user.username]))
    
    posts = p_user.posts.order_by("-created_at")

    followers, following = p_user.followers.count(), p_user.following.count()

    is_following = (
        request.user.is_authenticated
        and request.user.following.filter(pk=p_user.pk).exists()
    )
    context = {
        "p_user": p_user,
        "posts": posts,
        "followers": followers,
        "following": following,
        "is_following": is_following,
    }
    return render(request, "network/profile.html", context)