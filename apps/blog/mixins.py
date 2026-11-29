from rest_framework.exceptions import NotFound
from rest_framework.request import Request
from rest_framework.response import Response
from rest_framework.serializers import BaseSerializer

from django.core.cache import cache
from django.db.models import Count, Q, QuerySet
from django.shortcuts import get_object_or_404

from apps.blog.api_constants import CACHE_TIMEOUT, MAX_POST_ID
from apps.blog.models import Post


class CachedListMixin:
    def cached_list(
            self,
            key: str,
            queryset: QuerySet,
            serializer_class: type[BaseSerializer],
    ) -> Response:
        data = cache.get(key)
        if data is None:
            data = list(serializer_class(queryset, many=True).data)
            cache.set(key, data, timeout=CACHE_TIMEOUT)

        return Response(data)



class PostLookupMixin:
    request: Request

    def post_queryset(self) -> QuerySet[Post]:
        return (
            Post.objects.select_related("author", "category")
            .prefetch_related("tags")
            .annotate(comments_count=Count("comments"))
        )

    def get_post(self, pk: str, published_only: bool = False) -> Post:
        try:
            post_id = int(pk)
            if not 0 < post_id <= MAX_POST_ID:
                raise ValueError
        except (TypeError, ValueError) as error:
            raise NotFound() from error

        queryset = self.post_queryset()

        if published_only or not self.request.user.is_authenticated:
            queryset = queryset.filter(status=Post.Status.PUBLISHED)
        else:
            queryset = queryset.filter(
                Q(status=Post.Status.PUBLISHED)
                | Q(author_id=self.request.user.pk)
            )

        return get_object_or_404(queryset, pk=post_id)