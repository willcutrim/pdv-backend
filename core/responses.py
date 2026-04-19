from rest_framework.response import Response


def success_response(data=None, message: str = "Operacao realizada com sucesso.", status: int = 200):
    return Response(
        {
            "success": True,
            "data": data,
            "message": message,
        },
        status=status,
    )


def error_response(
    code: str,
    message: str,
    details=None,
    status: int = 400,
):
    return Response(
        {
            "success": False,
            "error": {
                "code": code,
                "message": message,
                "details": details or {},
            },
        },
        status=status,
    )
