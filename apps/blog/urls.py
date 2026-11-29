from rest_framework.routers import SimpleRouter

from apps.blog.views import CategoryViewSet, PostViewSet, TagViewSet

app_name = "blog"

router = SimpleRouter(trailing_slash=False)
router.register("categories", CategoryViewSet, basename="categories")
router.register("tags", TagViewSet, basename="tags")
router.register("posts", PostViewSet, basename="posts")

urlpatterns = router.urls