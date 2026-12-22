from fastapi import (
    FastAPI,
    HTTPException,
    Request,
)

from fastapi.exceptions import (
    RequestValidationError,
)

from fastapi.responses import JSONResponse

from starlette.exceptions import (
    HTTPException as StarletteHTTPException,
)

from .schemas import (
    ErrorDetail,
    ErrorResponse,
    ValidationIssue,
)


def to_http_error(
    error: str,
) -> HTTPException:
    mapping = {
        "http_404": (
            404,
            "document_not_found",
            "文档不存在",
        ),
        "deadline": (
            504,
            "upstream_timeout",
            "获取文档超出时间预算",
        ),
        "http_timeout": (
            504,
            "upstream_timeout",
            "上游响应超时",
        ),
        "http_429": (
            503,
            "upstream_unavailable",
            "上游暂时繁忙",
        ),
        "http_503": (
            503,
            "upstream_unavailable",
            "上游暂时不可用",
        ),
    }

    status, code, message = mapping.get(
        error,
        (
            502,
            "upstream_failure",
            "暂时无法从上游获取有效文档",
        ),
    )

    return HTTPException(
        status_code=status,
        detail={
            "code": code,
            "message": message,
        },
    )


def error_response(
    request: Request,
    status: int,
    detail: ErrorDetail,
    issues: list[ValidationIssue] | None = None,
    headers: dict[str, str] | None = None,
) -> JSONResponse:
    body = ErrorResponse(
        detail=detail,
        request_id=getattr(
            request.state,
            "request_id",
            "unavailable",
        ),
        issues=issues or [],
    )

    return JSONResponse(
        status_code=status,
        content=body.model_dump(mode="json"),
        headers=headers,
    )


def install_error_handlers(
    app: FastAPI,
) -> None:
    @app.exception_handler(
        StarletteHTTPException
    )
    async def http_error(
        request: Request,
        exc: StarletteHTTPException,
    ):
        if isinstance(exc.detail, dict):
            detail = ErrorDetail.model_validate(
                exc.detail
            )
        else:
            detail = ErrorDetail(
                code=f"http_{exc.status_code}",
                message="请求无法完成",
            )

        return error_response(
            request,
            exc.status_code,
            detail,
            headers=exc.headers,
        )

    @app.exception_handler(
        RequestValidationError
    )
    async def invalid_request(
        request: Request,
        exc: RequestValidationError,
    ):
        issues = [
            ValidationIssue(
                loc=list(item["loc"]),
                code=item["type"],
            )
            for item in exc.errors()
        ]

        return error_response(
            request,
            422,
            ErrorDetail(
                code="invalid_request",
                message="请求参数不符合要求",
            ),
            issues=issues,
        )

    @app.exception_handler(Exception)
    async def server_error(
        request: Request,
        exc: Exception,
    ):
        return error_response(
            request,
            500,
            ErrorDetail(
                code="internal_error",
                message="服务内部错误",
            ),
        )