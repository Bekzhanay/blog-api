from django.utils.text import slugify

from apps.blog.api_constants import DEFAULT_SLUG, FIRST_SLUG_SUFFIX
from apps.blog.constants import SLUG_MAX_LENGTH
from apps.blog.models import Post


def unique_post_slug(title: str) -> str:
    base = slugify(title)[:SLUG_MAX_LENGTH] or DEFAULT_SLUG
    slug = base
    suffix = FIRST_SLUG_SUFFIX

    while Post.objects.filter(slug=slug).exists():
        ending = f"-{suffix}"
        slug = f"{base[:SLUG_MAX_LENGTH - len(ending)]}{ending}"
        suffix += 1

    return slug