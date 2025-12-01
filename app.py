from flask import Flask, jsonify
from flask_restful import Api
from flask_jwt_extended import JWTManager
from config import Config
from models import db
from flask_cors import CORS
from auth import (
    UserLogin,
    RoleList,
    UserRegister,
    ChangePassword,
    createUser,
    initRoles,
)
from employee import (
    EmployeeList)

def create_app():
    app = Flask(__name__)
    app.config.from_object(Config)

    # Инициализация расширений
    db.init_app(app)
    jwt = JWTManager(app)
    CORS(app)
    api = Api(app)

    # Маршруты для работы с авторизацией
    api.add_resource(UserLogin, "/api/auth/login")
    api.add_resource(RoleList, "/api/auth/role/list")
    api.add_resource(UserRegister, "/api/auth/register")
    api.add_resource(ChangePassword, "/api/auth/password")

    # Маршруты для работы с сотрудниками
    api.add_resource(EmployeeList, "/api/employee/list")

    # Создание таблиц и начальных данных
    with app.app_context():
        db.create_all()
        initRoles()
        createUser(None)

    # Обработчики ошибок
    @app.errorhandler(404)
    def not_found(error):
        return jsonify({"error": "Resource not found"}), 404

    @app.errorhandler(500)
    def internal_error(error):
        return jsonify({"error": error}), 500

    return app


if __name__ == "__main__":
    app = create_app()
    app.run(debug=True)
