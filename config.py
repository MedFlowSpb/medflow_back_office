import os, enum


class Config:
    SECRET_KEY = os.environ.get("SECRET_KEY") or "your-secret-key-here"
    JWT_SECRET_KEY = os.environ.get("JWT_SECRET_KEY") or "jwt-secret-key"

    # База данных
    SQLALCHEMY_DATABASE_URI = (
        os.environ.get("DATABASE_URL")
        or "postgresql://medflow_back_office:12345@localhost:5555/medflow_back_office"
    )
    SQLALCHEMY_TRACK_MODIFICATIONS = False

    # JWT настройки
    JWT_ACCESS_TOKEN_EXPIRES = 3600  # 1 час


class DefaultRoles(enum.Enum):
    ADMIN = "Администратор"
    DOCTOR = "Врач"
    ASSISTANT = "Регистратор"


DEFAULT_USER = {
    "username": DefaultRoles.ADMIN.value,
    "password": "admin",
    "roles": [
        DefaultRoles.ADMIN.value,
        DefaultRoles.ASSISTANT.value,
        DefaultRoles.DOCTOR.value,
    ],
    "name": "Имя",
    "lastName": "Фамилия",
    "patronymic": "Отчество",
}
