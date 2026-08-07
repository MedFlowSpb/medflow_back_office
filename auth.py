from flask import request, jsonify
from flask_restful import Resource
from flask_jwt_extended import create_access_token, jwt_required, get_jwt
from models import db, User, UserRole, Role, Employee
from werkzeug.security import generate_password_hash, check_password_hash
from config import DefaultRoles, DEFAULT_USER
import uuid


class UserLogin(Resource):
    def post(self):
        """Аутентификация пользователя"""
        data = request.get_json()

        # Валидация входных данных
        if not data or not data.get("username") or not data.get("password"):
            return {"error": "Имя пользователя и пароль обязательны!"}, 400

        username = data["username"]
        password = data["password"]

        # Поиск пользователя в базе данных
        user = User.query.filter_by(username=username).first()
        # Проверка пользователя и пароля
        if user and check_password_hash(user.password, password):
            # Создание JWT токена
            roles = getUserRoles("id", user.id)
            employee = Employee.query.get(user.employee_id)
            accessToken = create_access_token(
                identity={
                    "userId": user.id,
                    "employeeId": user.employee_id,
                    "roles": roles,
                }
            )
            return jsonify(
                {
                    "employee": {
                        "id": employee.id,
                        "name": employee.first_name,
                        "lastName": employee.last_name,
                        "patronymic": employee.patronymic,
                        "roles": roles,
                    },
                    "accessToken": accessToken,
                }
            )

        return {"error": "Неправильное имя пользователя или пароль!"}, 401


class RoleList(Resource):
    @jwt_required()
    def get(self):
        userRoles = get_jwt().get("sub").get("roles")
        if not DefaultRoles.ADMIN.value in userRoles:
            return {"error": "Доступ запрещён"}, 403
        try:
            rolesList = Role.query.all()
            if rolesList:
                return jsonify(
                    [{"id": role.id, "name": role.name} for role in rolesList]
                )
            return []
        except Exception as e:
            return {"error": str(e)}, 500


class UserRegister(Resource):
    @jwt_required()
    def post(self):
        userRoles = get_jwt().get("sub").get("roles")
        if not DefaultRoles.ADMIN.value in userRoles:
            return {"error": "Доступ запрещён"}, 403
        """Регистрация нового пользователя"""
        return createUser(request.get_json())


class ChangePassword(Resource):
    @jwt_required()
    def post(self):
        """Смена пароля пользователя"""
        data = request.get_json()
        if not data or not data.get("oldPassword") or not data.get("newPassword"):
            return {
                "error": "Поля oldPassword и newPassword обязательны для заполнения"
            }, 400
        userData = get_jwt()["sub"]
        updatedUser = User.query.get(userData["employeeId"])
        if not updatedUser:
            return {"error": "Пользователь не найден"}, 404
        if updatedUser.password and not check_password_hash(
            updatedUser.password, data["oldPassword"]
        ):
            return {"error": "Старый пароль указан неверно"}, 400
        # Обновление пароля через репозиторий
        updatedUser.password = generate_password_hash(data["newPassword"])

        try:
            db.session.commit()
            return {"message": "Пароль успешно обновлен"}

        except Exception as e:
            db.session.rollback()
            return {"error": "Не удалось обновить пароль"}, 500


def getUserRoles(findByColumn, id):
    """
    Получает список ролей пользователя по employee_id
    """
    try:
        roles = (
            Role.query.join(UserRole, Role.id == UserRole.role_id)
            .join(User, UserRole.user_id == User.id)
            .filter(getattr(User, findByColumn) == id)
            .all()
        )

        return [role.name for role in roles]
    except Exception as e:
        print(f"Error getting user roles: {str(e)}")
        return []


def initRoles():
    # Создаем роли
    try:
        newRoles = [
            DefaultRoles.DOCTOR.value,
            DefaultRoles.ASSISTANT.value,
            DefaultRoles.ADMIN.value,
        ]
        for role in newRoles:
            newRole = Role.query.filter_by(name=role).first()
            if not newRole:
                newRole = Role(id=uuid.uuid4(), name=role)
                db.session.add(newRole)
                db.session.flush()
        db.session.commit()
    except Exception as e:
        db.session.rollback()
        print(f"Ошибка при создании ролей: {str(e)}")


class EmployeeDelete(Resource):
    @jwt_required()
    def delete(self, employee_id):
        """Удаление сотрудника, его учетной записи и ролей"""
        # Проверяем права администратора
        userRoles = get_jwt().get("sub").get("roles")
        if not DefaultRoles.ADMIN.value in userRoles:
            return {"error": "Доступ запрещён"}, 403

        try:
            # 1. Находим сотрудника
            employee = Employee.query.get(employee_id)
            if not employee:
                return {"error": "Сотрудник не найден"}, 404

            # 2. Находим пользователя (аккаунт), связанного с этим сотрудником
            user = User.query.filter_by(employee_id=employee_id).first()

            if user:
                # 3. Удаляем связи с ролями в таблице UserRole
                UserRole.query.filter_by(user_id=user.id).delete()
                # 4. Удаляем самого пользователя
                db.session.delete(user)

            # 5. Удаляем сотрудника
            db.session.delete(employee)

            # Применяем изменения в БД
            db.session.commit()
            return {"message": "Сотрудник успешно удален"}, 200

        except Exception as e:
            db.session.rollback()
            return {"error": f"Не удалось удалить сотрудника: {str(e)}"}, 500


class UpdateEmployeeRoles(Resource):
    @jwt_required()
    def put(self, employee_id):
        """Обновление ролей сотрудника"""
        userRoles = get_jwt().get("sub").get("roles")
        if not DefaultRoles.ADMIN.value in userRoles:
            return {"error": "Доступ запрещён"}, 403

        data = request.get_json()
        new_roles = data.get("roles")

        if not new_roles or len(new_roles) < 1:
            return {"error": "Необходимо указать хотя бы одну роль"}, 400

        try:
            # 1. Находим пользователя, привязанного к сотруднику
            user = User.query.filter_by(employee_id=employee_id).first()
            if not user:
                return {"error": "Пользователь не найден"}, 404

            # 2. Удаляем все текущие роли пользователя
            UserRole.query.filter_by(user_id=user.id).delete()
            db.session.flush()

            # 3. Добавляем новые роли
            for role_name in new_roles:
                role = Role.query.filter_by(name=role_name).first()
                if not role:
                    return {"error": f"Роль {role_name} не существует в системе"}, 400

                new_user_role = UserRole(
                    id=uuid.uuid4(), user_id=user.id, role_id=role.id
                )
                db.session.add(new_user_role)

            db.session.commit()
            return {"message": "Роли сотрудника успешно обновлены"}, 200

        except Exception as e:
            db.session.rollback()
            return {"error": f"Ошибка при обновлении ролей: {str(e)}"}, 500


def createUser(newUserData):
    if newUserData:
        if not newUserData.get("username") or not newUserData.get("password"):
            return {"error": "Поля Username и password обязательны для заполнения"}, 400
        if not newUserData.get("roles") or len(newUserData.get("roles")) < 1:
            return {"error": "Необходимо указать хотябы одну роль"}, 400
    else:
        newUserData = DEFAULT_USER
        # Проверяем, существует ли уже пользователь admin
    existingUser = User.query.filter_by(username=newUserData["username"]).first()
    if existingUser:
        return {"error": f"Пользователь {existingUser.username} уже существует"}, 400

    try:
        # Создаем сотрудника
        newEmployee = Employee(
            id=uuid.uuid4(),
            first_name=newUserData.get("name", ""),
            last_name=newUserData.get("lastName", ""),
            patronymic=newUserData.get("patronymic", ""),
        )
        db.session.add(newEmployee)
        db.session.flush()

        # Создаем данные аутентификации с хэшированным паролем
        newUser = User(
            id=uuid.uuid4(),
            employee_id=newEmployee.id,
            username=newUserData["username"],
            password=generate_password_hash(newUserData["password"]),
        )
        db.session.add(newUser)
        db.session.flush()

        newUserRoles = [
            UserRole(
                id=uuid.uuid4(),
                user_id=newUser.id,
                role_id=Role.query.filter_by(name=role).first().id,
            )
            for role in newUserData["roles"]
        ]
        db.session.add_all(newUserRoles)

        db.session.commit()

        return f"User with id {newUser.id} was created successfully"

    except Exception as e:
        db.session.rollback()
        return {"error": "User creation gone wrong"}, 500
