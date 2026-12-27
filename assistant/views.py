import logging

import anthropic
from django.db.models import F
from django.utils import timezone
from rest_framework import permissions, serializers
from rest_framework.response import Response
from rest_framework.throttling import UserRateThrottle
from rest_framework.views import APIView

from . import service
from .models import Usage

logger = logging.getLogger(__name__)


class AssistantThrottle(UserRateThrottle):
    scope = "assistant"


class Question(serializers.Serializer):
    message = serializers.CharField(max_length=500)


class Assistant(APIView):
    permission_classes = [permissions.IsAuthenticated]
    throttle_classes = [AssistantThrottle]

    def post(self, request):
        data = Question(data=request.data)
        data.is_valid(raise_exception=True)
        usage, _ = Usage.objects.get_or_create(user=request.user, day=timezone.localdate())
        if usage.input_tokens + usage.output_tokens >= service.DAILY_TOKEN_LIMIT:
            return Response({"detail": "Bugünkü limit bitdi."}, status=429)
        try:
            answer, sent, received = service.ask(data.validated_data["message"])
        except anthropic.APIError:
            logger.exception("The model API failed")
            return Response({"detail": "Köməkçi hazırda cavab vermir."}, status=503)
        Usage.objects.filter(pk=usage.pk).update(
            input_tokens=F("input_tokens") + sent, output_tokens=F("output_tokens") + received
        )
        return Response({"answer": answer})
