from flask import request, jsonify
from flask_restful import Resource
from flask_jwt_extended import jwt_required, get_jwt
from models import db, Employee, Shift, MedicalOffice, User, UserRole, Role
from config import DefaultRoles
import uuid
from datetime import datetime
from sqlalchemy import and_, or_
from auth import getUserRoles


class EmployeeList(Resource):
    @jwt_required()
    def get(self):
        userRoles = get_jwt().get("sub").get("roles")
        if not DefaultRoles.ADMIN.value in userRoles:
            return {"error": "Доступ запрещён"}, 403
        """Получение списка всех сотрудников"""
        try:
            employees = Employee.query.all()
            employees_list = []

            for employee in employees:
                employees_list.append(
                    {
                        "id": employee.id,
                        "firstName": employee.first_name,
                        "lastName": employee.last_name,
                        "patronymic": employee.patronymic,
                        "roles": [
                            role for role in getUserRoles("employee_id", employee.id)
                        ],
                    }
                )

            return jsonify(employees_list)

        except Exception as e:
            return {"error": f"Ошибка при получении списка сотрудников: {str(e)}"}, 500


""" ToDo
class EmployeeDetail(Resource):
    @jwt_required()
    def get(self, employee_id):
        #Получение информации о конкретном сотруднике
        try:
            employee = Employee.query.get(employee_id)
            if not employee:
                return {"error": "Сотрудник не найден"}, 404
            
            # Получаем пользователя и его роли
            user = User.query.filter_by(employee_id=employee.id).first()
            roles = []
            if user:
                user_roles = UserRole.query.filter_by(user_id=user.id).all()
                for user_role in user_roles:
                    role = Role.query.get(user_role.role_id)
                    if role:
                        roles.append(role.name)
            
            employee_data = {
                "id": employee.id,
                "first_name": employee.first_name,
                "last_name": employee.last_name,
                "patronymic": employee.patronymic,
                "roles": roles,
                "username": user.username if user else None
            }
            
            return jsonify(employee_data)
            
        except Exception as e:
            return {"error": f"Ошибка при получении информации о сотруднике: {str(e)}"}, 500

    @jwt_required()
    def put(self, employee_id):
        #Обновление информации о сотруднике
        user_roles = get_jwt().get("sub").get("roles")
        if DefaultRoles.ADMIN.value not in user_roles:
            return {"error": "Доступ запрещён"}, 403
        
        try:
            employee = Employee.query.get(employee_id)
            if not employee:
                return {"error": "Сотрудник не найден"}, 404
            
            data = request.get_json()
            if not data:
                return {"error": "Данные для обновления не предоставлены"}, 400
            
            # Обновляем основные данные сотрудника
            if 'first_name' in data:
                employee.first_name = data['first_name']
            if 'last_name' in data:
                employee.last_name = data['last_name']
            if 'patronymic' in data:
                employee.patronymic = data['patronymic']
            
            # Обновляем пользователя и роли, если предоставлены
            if 'username' in data or 'roles' in data:
                user = User.query.filter_by(employee_id=employee.id).first()
                if user:
                    if 'username' in data and data['username']:
                        # Проверяем, не занят ли username другим пользователем
                        existing_user = User.query.filter(
                            and_(User.username == data['username'], User.id != user.id)
                        ).first()
                        if existing_user:
                            return {"error": "Имя пользователя уже занято"}, 400
                        user.username = data['username']
                    
                    if 'roles' in data and isinstance(data['roles'], list):
                        # Удаляем старые роли
                        UserRole.query.filter_by(user_id=user.id).delete()
                        
                        # Добавляем новые роли
                        for role_name in data['roles']:
                            role = Role.query.filter_by(name=role_name).first()
                            if role:
                                new_user_role = UserRole(
                                    id=uuid.uuid4(),
                                    user_id=user.id,
                                    role_id=role.id
                                )
                                db.session.add(new_user_role)
            
            db.session.commit()
            
            return {"message": "Информация о сотруднике успешно обновлена"}
            
        except Exception as e:
            db.session.rollback()
            return {"error": f"Ошибка при обновлении информации о сотруднике: {str(e)}"}, 500
            """


class EmployeeShiftList(Resource):
    @jwt_required()
    def get(self, employeeId):
        """Получение смен сотрудника"""
        userRoles = get_jwt().get("sub").get("roles")
        if (
            not DefaultRoles.ADMIN.value in userRoles
            or not DefaultRoles.DOCTOR.value in userRoles
        ):
            return {"error": "Доступ запрещён"}, 403
        try:
            # Проверяем существование сотрудника
            employee = Employee.query.get(employeeId)
            if not employee:
                return {"error": "Сотрудник не найден"}, 404

            """
            # Получаем параметры запроса для фильтрации
            start_date = request.args.get('start_date')
            end_date = request.args.get('end_date')
            status = request.args.get('status')
            """

            # Строим запрос
            shifts = (
                Shift.query.filter(Shift.doctor_id == employeeId)
                .order_by(Shift.planed_start_timestamp)
                .all()
            )

            """if start_date:
                try:
                    start_datetime = datetime.fromisoformat(start_date)
                    query = query.filter(Shift.planed_start_timestamp >= start_datetime)
                except ValueError:
                    return {"error": "Неверный формат start_date"}, 400
            
            if end_date:
                try:
                    end_datetime = datetime.fromisoformat(end_date)
                    query = query.filter(Shift.planed_end_timestamp <= end_datetime)
                except ValueError:
                    return {"error": "Неверный формат end_date"}, 400
            
            if status:
                query = query.filter(Shift.status == status)"""

            shifts_list = []
            for shift in shifts:
                shifts_list.append(
                    {
                        "id": shift.id,
                        "planed_start_timestamp": (
                            shift.planed_start_timestamp.isoformat()
                            if shift.planed_start_timestamp
                            else None
                        ),
                        "planed_end_timestamp": (
                            shift.planed_end_timestamp.isoformat()
                            if shift.planed_end_timestamp
                            else None
                        ),
                        "actual_start_timestamp": (
                            shift.actual_start_timestamp.isoformat()
                            if shift.actual_start_timestamp
                            else None
                        ),
                        "actual_end_timestamp": (
                            shift.actual_end_timestamp.isoformat()
                            if shift.actual_end_timestamp
                            else None
                        ),
                        "status": shift.status,
                        "medical_office": {
                            "id": shift.medical_office.id,
                            "number": shift.medical_office.number,
                        },
                    }
                )

            return jsonify(shifts_list)

        except Exception as e:
            return {"error": f"Ошибка при получении смен сотрудника: {str(e)}"}, 500


class CurrentEmployeeShifts(Resource):
    @jwt_required()
    def get(self):
        """Получение смен текущего сотрудника"""
        try:
            employee_id = get_jwt().get("sub").get("employeeId")

            # Получаем параметры запроса
            start_date = request.args.get("start_date")
            end_date = request.args.get("end_date")
            status = request.args.get("status")

            # Строим запрос
            query = Shift.query.filter_by(doctor_id=employee_id)

            if start_date:
                try:
                    start_datetime = datetime.fromisoformat(start_date)
                    query = query.filter(Shift.planed_start_timestamp >= start_datetime)
                except ValueError:
                    return {"error": "Неверный формат start_date"}, 400

            if end_date:
                try:
                    end_datetime = datetime.fromisoformat(end_date)
                    query = query.filter(Shift.planed_end_timestamp <= end_datetime)
                except ValueError:
                    return {"error": "Неверный формат end_date"}, 400

            if status:
                query = query.filter(Shift.status == status)

            shifts = query.order_by(Shift.planed_start_timestamp).all()

            shifts_list = []
            for shift in shifts:
                medical_office = MedicalOffice.query.get(shift.medical_office_id)
                shifts_list.append(
                    {
                        "id": shift.id,
                        "planed_start_timestamp": (
                            shift.planed_start_timestamp.isoformat()
                            if shift.planed_start_timestamp
                            else None
                        ),
                        "planed_end_timestamp": (
                            shift.planed_end_timestamp.isoformat()
                            if shift.planed_end_timestamp
                            else None
                        ),
                        "actual_start_timestamp": (
                            shift.actual_start_timestamp.isoformat()
                            if shift.actual_start_timestamp
                            else None
                        ),
                        "actual_end_timestamp": (
                            shift.actual_end_timestamp.isoformat()
                            if shift.actual_end_timestamp
                            else None
                        ),
                        "status": shift.status,
                        "medical_office": (
                            {"id": medical_office.id, "number": medical_office.number}
                            if medical_office
                            else None
                        ),
                    }
                )

            return jsonify(shifts_list)

        except Exception as e:
            return {"error": f"Ошибка при получении смен: {str(e)}"}, 500


class DoctorList(Resource):
    @jwt_required()
    def get(self):
        """Получение списка врачей (сотрудников с ролью врача)"""
        try:
            # Находим ID роли врача
            doctor_role = Role.query.filter_by(name=DefaultRoles.DOCTOR.value).first()
            if not doctor_role:
                return {"error": "Роль врача не найдена"}, 404

            # Находим пользователей с ролью врача
            doctor_user_roles = UserRole.query.filter_by(role_id=doctor_role.id).all()
            doctor_users = [User.query.get(ur.user_id) for ur in doctor_user_roles]

            doctors_list = []
            for user in doctor_users:
                if user:
                    employee = Employee.query.get(user.employee_id)
                    if employee:
                        doctors_list.append(
                            {
                                "id": employee.id,
                                "first_name": employee.first_name,
                                "last_name": employee.last_name,
                                "patronymic": employee.patronymic,
                                "user_id": user.id,
                            }
                        )

            return jsonify(doctors_list)

        except Exception as e:
            return {"error": f"Ошибка при получении списка врачей: {str(e)}"}, 500
