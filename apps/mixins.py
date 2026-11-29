from typing import Any

from rest_framework.serializers import BaseSerializer


class SerializerValidationMixin:
    def validate_data(
            self,
            serializer_class: type[BaseSerializer],
            data: Any,
            **kwargs: Any,
    ) -> BaseSerializer:
        serializer = serializer_class(data=data, **kwargs)
        serializer.is_valid(raise_exception=True)
        return serializer