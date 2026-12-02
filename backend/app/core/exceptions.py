from fastapi import Request, status
from fastapi.responses import JSONResponse


class AppException(Exception):
    """Базовое исключение приложения."""

    def __init__(
        self,
        detail: str = "Внутренняя ошибка сервера",
        status_code: int = status.HTTP_500_INTERNAL_SERVER_ERROR,
        headers: dict[str, str] | None = None,
    ):
        self.detail = detail
        self.status_code = status_code
        self.headers = headers
        super().__init__(detail)


class BadRequestError(AppException):
    def __init__(self, detail: str = "Некорректный запрос"):
        super().__init__(detail=detail, status_code=status.HTTP_400_BAD_REQUEST)


class UnauthorizedError(AppException):
    def __init__(self, detail: str = "Не удалось проверить учетные данные"):
        super().__init__(
            detail=detail,
            status_code=status.HTTP_401_UNAUTHORIZED,
            headers={"WWW-Authenticate": "Bearer"},
        )


class ForbiddenError(AppException):
    def __init__(self, detail: str = "Недостаточно прав для выполнения действия"):
        super().__init__(detail=detail, status_code=status.HTTP_403_FORBIDDEN)


class NotFoundError(AppException):
    def __init__(self, detail: str = "Ресурс не найден"):
        super().__init__(detail=detail, status_code=status.HTTP_404_NOT_FOUND)


class UserAlreadyExistsError(BadRequestError):
    def __init__(self):
        super().__init__(detail="Пользователь с таким email уже существует")


class InvalidCredentialsError(UnauthorizedError):
    def __init__(self):
        super().__init__(detail="Неверный email или пароль")


class NotInFamilyError(BadRequestError):
    def __init__(self, detail: str = "Вы не состоите в семье"):
        super().__init__(detail=detail)


class AlreadyInFamilyError(BadRequestError):
    def __init__(self):
        super().__init__(detail="Пользователь уже состоит в семейной группе")


class FamilyNotFoundError(NotFoundError):
    def __init__(self):
        super().__init__(detail="Неверный код приглашения")


class CategoryNotFoundError(NotFoundError):
    def __init__(self):
        super().__init__(detail="Категория не найдена")


class CategoryInUseError(BadRequestError):
    def __init__(self):
        super().__init__(
            detail="Невозможно удалить категорию: к ней привязаны существующие транзакции. Сначала удалите или перенесите их."
        )


class TransactionNotFoundError(NotFoundError):
    def __init__(self):
        super().__init__(detail="Транзакция не найдена")


def app_exception_handler(request: Request, exc: AppException) -> JSONResponse:
    return JSONResponse(
        status_code=exc.status_code,
        content={"detail": exc.detail},
        headers=exc.headers,
    )
