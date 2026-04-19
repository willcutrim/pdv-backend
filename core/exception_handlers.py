from django.core.exceptions import PermissionDenied
from django.http import Http404
from rest_framework import exceptions, status
from rest_framework.views import exception_handler

from core.exceptions import ApplicationError
from core.responses import error_response


def custom_exception_handler(exc, context):
    if isinstance(exc, ApplicationError):
        return error_response(
            code=exc.code,
            message=exc.message,
            details=exc.details,
            status=exc.status_code,
        )

    if isinstance(exc, Http404):
        return error_response(
            code="NOT_FOUND",
            message="Registro nao encontrado.",
            status=status.HTTP_404_NOT_FOUND,
        )

    if isinstance(exc, PermissionDenied):
        return error_response(
            code="PERMISSION_DENIED",
            message="Permissao negada.",
            status=status.HTTP_403_FORBIDDEN,
        )

    response = exception_handler(exc, context)
    if response is None:
        return response

    code = "API_ERROR"
    if isinstance(exc, exceptions.ValidationError):
        code = "VALIDATION_ERROR"
    elif isinstance(exc, exceptions.AuthenticationFailed):
        code = "AUTHENTICATION_FAILED"
    elif isinstance(exc, exceptions.NotAuthenticated):
        code = "NOT_AUTHENTICATED"
    elif isinstance(exc, exceptions.PermissionDenied):
        code = "PERMISSION_DENIED"

    return error_response(
        code=code,
        message=str(getattr(exc, "default_detail", "Erro ao processar a requisicao.")),
        details=response.data,
        status=response.status_code,
    )
