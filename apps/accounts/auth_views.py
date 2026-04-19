from rest_framework.permissions import AllowAny
from rest_framework_simplejwt.serializers import TokenRefreshSerializer
from rest_framework_simplejwt.views import TokenViewBase

from apps.accounts.auth_serializers import AuthenticatedUserSerializer, LoginSerializer
from core.permissions import IsAuthenticatedAndActive
from core.responses import success_response
from core.views import BaseAPIView


class LoginAPIView(TokenViewBase):
    authentication_classes = ()
    permission_classes = (AllowAny,)
    serializer_class = LoginSerializer

    def post(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        return success_response(
            data=serializer.validated_data,
            message="Login realizado com sucesso.",
        )


class RefreshTokenAPIView(TokenViewBase):
    authentication_classes = ()
    permission_classes = (AllowAny,)
    serializer_class = TokenRefreshSerializer

    def post(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        return success_response(
            data={"tokens": serializer.validated_data},
            message="Token atualizado com sucesso.",
        )


class MeAPIView(BaseAPIView):
    permission_classes = (IsAuthenticatedAndActive,)

    def get(self, request, *args, **kwargs):
        serializer = AuthenticatedUserSerializer(
            request.user,
            context={"request": request},
        )
        return success_response(data=serializer.data)
