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
    EmployeeDelete,
    UpdateEmployeeRoles,
)
from employee import EmployeeList, EmployeeShiftList

from office import OfficeList, AddOffice, DeleteOffice


def create_app():
    app = Flask(__name__)
    app.config.from_object(Config)

    # Инициализация расширений
    db.init_app(app)
    jwt = JWTManager(app)
    CORS(
        app,
        resources={r"/api/*": {"origins": "*"}},
        methods=["GET", "POST", "PUT", "DELETE", "OPTIONS"],
    )
    api = Api(app)

    # Маршруты для работы с авторизацией
    api.add_resource(UserLogin, "/api/auth/login")
    api.add_resource(RoleList, "/api/auth/role/list")
    api.add_resource(UserRegister, "/api/auth/register")
    api.add_resource(ChangePassword, "/api/auth/password")

    # Маршруты для работы с сотрудниками
    api.add_resource(EmployeeList, "/api/employee/list")
    api.add_resource(EmployeeShiftList, "/api/employee/<uuid:employeeId>/shift/list")
    api.add_resource(EmployeeDelete, "/api/employee/<string:employee_id>")
    api.add_resource(UpdateEmployeeRoles, "/api/employee/<string:employee_id>/roles")

    # api.add_resource(EmployeeShift, "/api/employee/<uuid:employeeId>/shift/<uuid:shiftId>")

    # Маршруты для работы с кабинетами
    api.add_resource(OfficeList, "/api/office/list")
    api.add_resource(AddOffice, "/api/office")
    api.add_resource(DeleteOffice, "/api/office/<string:office_id>")

    # Создание таблиц и начальных данных
    with app.app_context():
        db.create_all()
        initRoles()
        createUser(None)  # создание дефолтного пользователя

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
