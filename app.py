from flask import Flask, jsonify
from flask_restful import Api
from flask_jwt_extended import JWTManager
from config import Config
from models import db, UserRepository
from auth import UserLogin, UserRegister, ChangePassword, UserProfile

def create_app():
    app = Flask(__name__)
    app.config.from_object(Config)
    
    # Инициализация расширений
    db.init_app(app)
    jwt = JWTManager(app)
    api = Api(app)
    
    # Регистрация маршрутов
    api.add_resource(UserLogin, '/api/auth/login')
    api.add_resource(UserRegister, '/api/auth/register')
    api.add_resource(ChangePassword, '/api/auth/change-password')
    api.add_resource(UserProfile, '/api/users/<int:user_id>')
    
    # Создание таблиц и начальных данных
    with app.app_context():
        db.create_all()
        create_initial_users()
    
    # Обработчики ошибок
    @app.errorhandler(404)
    def not_found(error):
        return jsonify({'error': 'Resource not found'}), 404
    
    @app.errorhandler(500)
    def internal_error(error):
        return jsonify({'error': 'Internal server error'}), 500
    
    return app

def create_initial_users():
    """Создание начальных пользователей при запуске"""
    # Проверяем, есть ли уже пользователи
    if not UserRepository.find_by_username('admin'):
        user, error = UserRepository.create_user(
            username='admin',
            password='admin123',
            role='admin'
        )
        if user and not error:
            db.session.add(user)
            db.session.commit()
            print("Admin user created")
    
    if not UserRepository.find_by_username('user'):
        user, error = UserRepository.create_user(
            username='user',
            password='user123',
            role='user'
        )
        if user and not error:
            db.session.add(user)
            db.session.commit()
            print("Test user created")

if __name__ == '__main__':
    app = create_app()
    app.run(debug=True)