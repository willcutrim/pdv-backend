from rest_framework import status


class ApplicationError(Exception):
    code = "APPLICATION_ERROR"
    message = "Erro na aplicacao."
    status_code = status.HTTP_400_BAD_REQUEST

    def __init__(self, message: str | None = None, code: str | None = None, details=None):
        self.message = message or self.message
        self.code = code or self.code
        self.details = details or {}
        super().__init__(self.message)


class BusinessRuleError(ApplicationError):
    code = "BUSINESS_RULE_ERROR"


class NotFoundError(ApplicationError):
    code = "NOT_FOUND"
    message = "Registro nao encontrado."
    status_code = status.HTTP_404_NOT_FOUND


class ConflictError(ApplicationError):
    code = "CONFLICT"
    message = "Conflito ao processar a operacao."
    status_code = status.HTTP_409_CONFLICT


class PermissionDeniedError(ApplicationError):
    code = "PERMISSION_DENIED"
    message = "Permissao negada."
    status_code = status.HTTP_403_FORBIDDEN
