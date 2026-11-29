from rest_framework import status
from rest_framework.decorators import action
from rest_framework.permissions import AllowAny
from rest_framework.request import Request
from rest_framework.response import Response
from rest_framework.viewsets import ViewSet

from apps.blog.api_constants import CATEGORIES_CACHE_KEY, TAGS_CACHE_KEY
from apps.blog.mixins import CachedListMixin, PostLookupMixin
from apps.blog.models import Category, Comment, Post, Tag
from apps.blog.pagination import PostPagination
from apps.blog.permissions import PostPermission
from apps.blog.serializers import (
    CategorySerializer,
    CommentSerializer,
    CommentWriteSerializer,
    PostDetailSerializer,
    PostListSerializer,
    PostWriteSerializer,
    TagSerializer,
)
from apps.blog.tasks import send_new_comment_email
from apps.blog.utils import unique_post_slug
from apps.mixins import SerializerValidationMixin


class CategoryViewSet(CachedListMixin, ViewSet):
    permission_classes = [AllowAny]

    def list(self, request: Request) -> Response:
        return self.cached_list(
            CATEGORIES_CACHE_KEY,
            Category.objects.order_by("name"),
            CategorySerializer,
        )



class TagViewSet(CachedListMixin, ViewSet):
    permission_classes = [AllowAny]

    def list(self, request: Request) -> Response:
        return self.cached_list(
            TAGS_CACHE_KEY,
            Tag.objects.order_by("name"),
            TagSerializer,
        )



class PostViewSet(SerializerValidationMixin, PostLookupMixin, ViewSet):
    permission_classes = [PostPermission]

    def list(self, request: Request) -> Response:
        posts = (
            self.post_queryset()
            .filter(status=Post.Status.PUBLISHED)
            .order_by("-created_at", "-pk")
        )

        category = request.query_params.get("category")
        if category is not None:
            posts = posts.filter(category__slug=category)

        paginator = PostPagination()
        page = paginator.paginate_queryset(posts, request, view=self)
        data = PostListSerializer(page, many=True).data
        return paginator.get_paginated_response(data)

    def retrieve(self, request: Request, pk: str) -> Response:
        post = self.get_post(pk)
        return Response(PostDetailSerializer(post).data)

    def create(self, request: Request) -> Response:
        serializer = self.validate_data(PostWriteSerializer, request.data)
        post = serializer.save(
            author=request.user,
            slug=unique_post_slug(serializer.validated_data["title"]),
        )
        post = self.get_post(str(post.pk))

        return Response(
            PostDetailSerializer(post).data,
            status=status.HTTP_201_CREATED,
        )

    def partial_update(self, request: Request, pk: str) -> Response:
        post = self.get_post(pk)
        self.check_object_permissions(request, post)

        serializer = self.validate_data(
            PostWriteSerializer,
            request.data,
            instance=post,
            partial=True,
        )
        serializer.save()
        post = self.get_post(pk)

        return Response(PostDetailSerializer(post).data)

    def destroy(self, request: Request, pk: str) -> Response:
        post = self.get_post(pk)
        self.check_object_permissions(request, post)
        post.delete()

        return Response(status=status.HTTP_204_NO_CONTENT)

    @action(detail=True, methods=["get", "post"], url_path="comments")
    def comments(self, request: Request, pk: str) -> Response:
        post = self.get_post(pk, published_only=True)

        if request.method == "GET":
            comments = (
                Comment.objects.filter(post=post)
                .select_related("author")
                .order_by("created_at", "pk")
            )
            return Response(CommentSerializer(comments, many=True).data)

        serializer = self.validate_data(CommentWriteSerializer, request.data)
        comment = serializer.save(post=post, author=request.user)
        send_new_comment_email.delay(comment.pk)

        return Response(
            CommentSerializer(comment).data,
            status=status.HTTP_201_CREATED,
        )