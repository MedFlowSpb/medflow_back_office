from flask import request, jsonify
from flask_restful import Resource
from flask_jwt_extended import jwt_required, get_jwt
from models import db, MedicalOffice
from config import DefaultRoles
import uuid


class OfficeList(Resource):
    @jwt_required()
    def get(self):
        userRoles = get_jwt().get("sub").get("roles")
        if not DefaultRoles.ADMIN.value in userRoles:
            return {"error": "Доступ запрещён"}, 403
        try:
            offices = MedicalOffice.query.all()
            if offices:
                return jsonify(
                    [{"id": office.id, "number": office.number} for office in offices]
                )
            return []
        except Exception as e:
            return {"error": str(e)}, 500


class AddOffice(Resource):
    @jwt_required()
    def post(self):
        userRoles = get_jwt().get("sub").get("roles")
        if not DefaultRoles.ADMIN.value in userRoles:
            return {"error": "Доступ запрещён"}, 403
        newOffice = request.get_json()
        if not newOffice["number"]:
            return {"error": "Необходимо указать номер кабинета"}, 400
        try:
            office = MedicalOffice.query.filter_by(number=newOffice["number"]).first()
            if office:
                return {
                    "error": f"Кабинет с номером {office.number} уже существует"
                }, 400
            office = MedicalOffice(id=uuid.uuid4(), number=newOffice["number"])
            db.session.add(office)
            db.session.commit()
            return f"Кабинет {office.number} успешно создан"
        except Exception as e:
            return {"error": str(e)}, 500


class DeleteOffice(Resource):
    @jwt_required()
    def delete(self, office_id):
        """Удаление кабинета по ID"""
        userRoles = get_jwt().get("sub").get("roles")
        if not DefaultRoles.ADMIN.value in userRoles:
            return {"error": "Доступ запрещён"}, 403

        try:
            # Ищем кабинет в базе данных
            office = MedicalOffice.query.get(office_id)
            if not office:
                return {"error": "Кабинет не найден"}, 404

            db.session.delete(office)
            db.session.commit()
            return {"message": f"Кабинет {office.number} успешно удален"}, 200

        except Exception as e:
            db.session.rollback()
            return {"error": str(e)}, 500