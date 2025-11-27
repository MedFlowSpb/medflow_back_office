from flask import Flask, jsonify
from flask_restful import Api
from flask_jwt_extended import JWTManager
from config import Config
from models import db, AuthData, Role, Employee, EmployeeRole

# from auth import UserLogin, UserRegister, ChangePassword, UserProfile
from werkzeug.security import generate_password_hash
import uuid


def create_app():
    app = Flask(__name__)
    app.config.from_object(Config)

    # Инициализация расширений
    db.init_app(app)
    jwt = JWTManager(app)
    api = Api(app)

    # Регистрация маршрутов
    """api.add_resource(UserLogin, "/api/auth/login")
    api.add_resource(UserRegister, "/api/auth/register")
    api.add_resource(ChangePassword, "/api/auth/change-password")
    api.add_resource(UserProfile, "/api/users/<int:user_id>")"""

    # Создание таблиц и начальных данных
    with app.app_context():
        db.create_all()
        create_initial_users()

    # Обработчики ошибок
    @app.errorhandler(404)
    def not_found(error):
        return jsonify({"error": "Resource not found"}), 404

    @app.errorhandler(500)
    def internal_error(error):
        return jsonify({"error": "Internal server error"}), 500

    return app


def create_initial_users():
    try:
        # Проверяем, существует ли уже пользователь admin
        existing_admin = AuthData.query.filter_by(username="admin").first()
        if existing_admin:
            print("Пользователь admin уже существует")
            return

        # Создаем роль для администратора
        admin_role = Role.query.filter_by(name="admin").first()
        if not admin_role:
            admin_role = Role(id=uuid.uuid4(), name="admin")
            db.session.add(admin_role)
            db.session.flush()

        # Создаем сотрудника
        admin_employee = Employee(
            id=uuid.uuid4(), first_name="Name", last_name="Surname", patronymic=""
        )
        db.session.add(admin_employee)
        db.session.flush()

        # Создаем данные аутентификации с хэшированным паролем
        admin_auth = AuthData(
            id=uuid.uuid4(),
            employee_id=admin_employee.id,
            username="admin",
            password=generate_password_hash("admin123"),
        )
        db.session.add(admin_auth)

        admin_role = EmployeeRole(
            id=uuid.uuid4(),
            employee_id=admin_employee.id,
            role_id=admin_role.id
        )
        db.session.add(admin_role)

        db.session.commit()
        print("Пользователь admin успешно создан с хэшированным паролем")

    except Exception as e:
        db.session.rollback()
        print(f"Ошибка при создании пользователя admin: {str(e)}")


if __name__ == "__main__":
    app = create_app()
    app.run(debug=True)
