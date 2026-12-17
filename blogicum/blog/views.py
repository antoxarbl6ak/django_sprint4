from django.shortcuts import render, get_object_or_404, redirect
from django.utils import timezone
from django.urls import reverse_lazy
from django.contrib.auth import get_user_model
from django.contrib.auth.mixins import LoginRequiredMixin, UserPassesTestMixin
from django.core.exceptions import PermissionDenied
from django.core.mail import send_mail
from django.views.generic import (
    ListView,
    DetailView,
    CreateView,
    UpdateView,
    DeleteView,
)

from .models import Category, Post, Comment
from .mixins import PostsWithCommentCountMixin, PublishedOrOwnedMixin
from .forms import PostForm, CommentForm, UserProfileForm


User = get_user_model()


class ProfilePostsListView(PostsWithCommentCountMixin, PublishedOrOwnedMixin, ListView):
    model = Post
    template_name = "blog/profile.html"\

    def get_queryset(self):
        self.profile = get_object_or_404(User, username=self.kwargs["username"])
        return super().get_queryset().filter(author=self.profile)

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["profile"] = self.profile
        return context
    

class ProfileUpdateView(LoginRequiredMixin, UserPassesTestMixin, UpdateView):
    model = User
    form_class = UserProfileForm
    template_name = "blog/user.html"

    def get_object(self, queryset=None):
        return self.request.user

    def test_func(self):
        return self.get_object() == self.request.user

    def get_success_url(self):
        return reverse_lazy(
            "blog:profile", kwargs={"username": self.request.user.username}
        )

    def form_valid(self, form):
        return super().form_valid(form)


class PostListView(PostsWithCommentCountMixin, ListView):
    model = Post
    template_name = "blog/index.html"

    def get_queryset(self):
        return super().get_queryset().filter(pub_date__lte=timezone.now(), 
                         is_published=True, 
                         category__is_published=True)


class PostDetailView(PostsWithCommentCountMixin, PublishedOrOwnedMixin, DetailView):
    model = Post
    template_name = "blog/detail.html"
    pk_url_kwarg = "post_id"
    context_object_name = "post"

    def get_queryset(self):
        return super().get_queryset().prefetch_related("comments__author")

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["comments"] = self.object.comments.all()
        context["form"] = CommentForm()
        return context


class PostCategoryListView(PostsWithCommentCountMixin, ListView):
    model = Post
    template_name = "blog/category.html"

    def get_queryset(self):
        self.category = get_object_or_404(
            Category,
            slug=self.kwargs["category_slug"],
            is_published=True,
        )
        return super().get_queryset().filter(
            pub_date__lte=timezone.now(), 
            is_published=True,
            category=self.category)

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["category"] = self.category
        return context
    

class PostCreateView(LoginRequiredMixin, CreateView):
    model = Post
    form_class = PostForm
    template_name = "blog/create.html"

    def form_valid(self, form):
        form.instance.author = self.request.user
        return super().form_valid(form)

    def get_success_url(self):
        return reverse_lazy(
            "blog:profile", kwargs={"username": self.request.user.username})


class PostUpdateView(LoginRequiredMixin, UpdateView):
    model = Post
    form_class = PostForm
    template_name = "blog/create.html"
    pk_url_kwarg = "post_id"

    def dispatch(self, request, *args, **kwargs):
        if request.user.is_authenticated:
            post = self.get_object()
            if post.author_id != request.user.id:
                return redirect('blog:post_detail', post_id=post.id)
        return super().dispatch(request, *args, **kwargs)

    def get_success_url(self):
        return reverse_lazy('blog:post_detail', kwargs={"post_id": self.kwargs["post_id"]})


class PostDeleteView(LoginRequiredMixin, UserPassesTestMixin, DeleteView):
    model = Post
    form_class = PostForm
    template_name = "blog/create.html"
    pk_url_kwarg = "post_id"

    def test_func(self):
        post = self.get_object()
        return post.author == self.request.user

    def get_success_url(self):
        return reverse_lazy("blog:profile", kwargs={"username": self.request.user.username})


class CommentCreateView(LoginRequiredMixin, CreateView):
    model = Comment
    form_class = CommentForm
    template_name = "blog/comment.html"

    def form_valid(self, form):
        post = get_object_or_404(Post, id=self.kwargs["post_id"])
        form.instance.author = self.request.user
        form.instance.post = post
        response = super().form_valid(form)

        if post.author.email:
            send_mail(
                subject="Новый комментарий к вашему посту",
                message=(
                    f"Пользователь {self.request.user.username} оставил комментарий "
                    f"под вашим постом «{post.title}»:\n\n"
                    f"{form.instance.text}"
                ),
                from_email=None,
                recipient_list=[post.author.email],
                fail_silently=True,
            )

        return response

    def get_success_url(self):
        return reverse_lazy('blog:post_detail', kwargs={"post_id": self.kwargs["post_id"]})


class CommentUpdateView(LoginRequiredMixin, UserPassesTestMixin, UpdateView):
    model = Comment
    form_class = CommentForm
    template_name = "blog/comment.html"
    pk_url_kwarg = "comment_id"

    def test_func(self):
        comment = self.get_object()
        return comment.author == self.request.user
    
    def get_success_url(self):
            return reverse_lazy('blog:post_detail', kwargs={"post_id": self.kwargs["post_id"]})


class CommentDeleteView(LoginRequiredMixin, UserPassesTestMixin, DeleteView):
    model = Comment
    form_class = CommentForm
    template_name = "blog/comment.html"
    pk_url_kwarg = "comment_id"

    def test_func(self):
        comment = self.get_object()
        return comment.author == self.request.user

    def get_success_url(self):
                return reverse_lazy('blog:post_detail', kwargs={"post_id": self.kwargs["post_id"]})
