from django.db.models import Count, Q
from django.utils import timezone


class PostsWithCommentCountMixin:
    paginate_by = 10

    def get_queryset(self):
        return (
            super().get_queryset()
            .select_related("author", "category", "location")
            .annotate(comment_count=Count("comments"))
            .order_by("-pub_date")
        )


class PublishedOrOwnedMixin:
    def get_queryset(self):
        qs = super().get_queryset()
        now = timezone.now()
        if self.request.user.is_authenticated:
            return qs.filter(Q(pub_date__lte=now, 
                               is_published=True, 
                               category__is_published=True)
                               | Q(author=self.request.user))
        return qs.filter(pub_date__lte=now, 
                         is_published=True, 
                         category__is_published=True)