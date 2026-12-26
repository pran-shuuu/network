from django.contrib.auth import authenticate, login, logout
from django.db import IntegrityError
from django.http import HttpResponse, HttpResponseRedirect, JsonResponse
from django.shortcuts import render, get_object_or_404
from django.urls import reverse
from django.contrib.auth.decorators import login_required
from django.core.paginator import Paginator
import json

from .models import User, Post


def index(request):

    if request.method == "POST" and request.user.is_authenticated:
        content = (request.POST.get("content") or "").strip()
        if content:
            Post.objects.create(author=request.user, content=content)
        return HttpResponseRedirect(reverse("index"))
    
    posts = Post.objects.order_by("-created_at")
    p = Paginator(posts, 10)
    page_number = request.GET.get("page")
    page_obj = p.get_page(page_number)
    
    return render(request, "network/index.html", {"posts": page_obj})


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
    p = Paginator(posts, 10)
    page_number = request.GET.get("page")
    page_obj = p.get_page(page_number)

    followers, following = p_user.followers.count(), p_user.following.count()

    is_following = (
        request.user.is_authenticated
        and request.user.following.filter(pk=p_user.pk).exists()
    )
    context = {
        "p_user": p_user,
        "posts": page_obj,
        "followers": followers,
        "following": following,
        "is_following": is_following,
    }
    return render(request, "network/profile.html", context)

@login_required(login_url='/login/')
def following(request):
    posts = Post.objects.filter(author__in=request.user.following.all()).order_by("-created_at")
    p = Paginator(posts, 10)
    page_number = request.GET.get("page")
    page_obj = p.get_page(page_number)

    return render(request, "network/following.html", {"posts": page_obj})

def edit_post(request, post_id):
    if not request.user.is_authenticated:
        return JsonResponse(
        {'error': 'Forbidden.'},
        status=403,
        )
    if request.method == "PUT":
        post = get_object_or_404(Post, pk=post_id)
        if post.author != request.user:
            return JsonResponse(
                    {'error': 'Forbidden.'},
                    status=403,
                    )
        data = json.loads(request.body)
        content = (data.get("content") or "").strip()
        if not content:
            return JsonResponse(
                                {'error': 'Bad Request.'},
                                status=400,
                                )
        post.content = content
        post.save(update_fields=["content"])
        return JsonResponse({"id": post.id, "content": content}, status=200)
    else:
        return JsonResponse({"error": "Method not allowed."}, status=405)

@login_required
def like(request, post_id):
    if request.method != "POST":
        return JsonResponse({"error": "Method not allowed."}, status=405)

    post = get_object_or_404(Post, pk=post_id)
    if post.likes.filter(pk=request.user.pk).exists():
        post.likes.remove(request.user)
        liked = False
    else:
        post.likes.add(request.user)
        liked = True

    return JsonResponse({"liked": liked, "likes_count": post.likes.count()})