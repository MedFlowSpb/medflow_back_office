from flask import request, jsonify
from flask_restful import Resource
from flask_jwt_extended import create_access_token, jwt_required
from models import db, AuthData, EmployeeRole, Role
from werkzeug.security import check_password_hash


class UserLogin(Resource):
    def post(self):
        """Аутентификация пользователя"""
        data = request.get_json()

        # Валидация входных данных
        if not data or not data.get("username") or not data.get("password"):
            return {"error": "Username and password are required"}, 400

        username = data["username"]
        password = data["password"]

        # Поиск пользователя в базе данных
        user = AuthData.query.filter_by(username=username).first()
        # Проверка пользователя и пароля
        if user and check_password_hash(user.password, password):
            # Создание JWT токена
            accessToken = create_access_token(
                identity={"userId": user.id, "roles": user.getUserRoles()}
            )

            return accessToken

        return {"error": "Invalid username or password"}, 401


class RoleList(Resource):
    @jwt_required()
    def get(self):
        try:
            rolesList = Role.query.all()
            if rolesList:
                return jsonify([{"id":role.id, "name":role.name} for role in rolesList])
            return []
        except Exception as e:
            return {'error': str(e)}, 500
    


class UserRegister(Resource):
    def post(self):
        """Регистрация нового пользователя"""
        data = request.get_json()

        # Валидация входных данных
        if not data or not data.get("username") or not data.get("password"):
            return {"error": "Username and password are required"}, 400

        username = data["username"]
        password = data["password"]
        email = data.get("email")
        role = data.get("role", "user")

        # Создание пользователя через репозиторий
        # user, error = UserRepository.create_user(username, password, email, role)

        if error:
            return {"error": error}, 400

        # Сохранение в базу данных
        try:
            db.session.add(user)
            db.session.commit()

            return {"message": "User created successfully", "user": user.to_dict()}, 201

        except Exception as e:
            db.session.rollback()
            return {"error": "Could not create user"}, 500


class ChangePassword(Resource):
    @jwt_required()
    def post(self):
        """Смена пароля пользователя"""
        data = request.get_json()

        if not data or not data.get("user_id") or not data.get("new_password"):
            return {"error": "User ID and new password are required"}, 400

        user_id = data["user_id"]
        new_password = data["new_password"]

        # Обновление пароля через репозиторий
        user, error = UserRepository.update_user_password(user_id, new_password)

        if error:
            return {"error": error}, 404

        try:
            db.session.commit()
            return {"message": "Password updated successfully"}

        except Exception as e:
            db.session.rollback()
            return {"error": "Could not update password"}, 500


class UserProfile(Resource):
    def get(self, user_id):
        """Получение профиля пользователя"""
        user = UserRepository.find_by_id(user_id)

        if not user:
            return {"error": "User not found"}, 404

        return {"user": user.to_dict()}
