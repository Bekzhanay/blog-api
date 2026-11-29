from rest_framework.routers import SimpleRouter

from django.urls import path

from apps.auths.views import HeaderTokenRefreshView, UserViewSet

app_name = "auths"

router = SimpleRouter(trailing_slash=False)
router.register("users", UserViewSet, basename="users")

urlpatterns = [
    path("token/refresh", HeaderTokenRefreshView.as_view(), name="refresh"),
] + router.urls