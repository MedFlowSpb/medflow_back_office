from flask_sqlalchemy import SQLAlchemy
from werkzeug.security import generate_password_hash, check_password_hash

db = SQLAlchemy()

class User(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    password_hash = db.Column(db.String(120), nullable=False)
    role = db.Column(db.String(20), default='user')
    email = db.Column(db.String(120), unique=True, nullable=True)
    created_at = db.Column(db.DateTime, default=db.func.current_timestamp())
    is_active = db.Column(db.Boolean, default=True)

    def set_password(self, password):
        """Установка хешированного пароля"""
        self.password_hash = generate_password_hash(password)

    def check_password(self, password):
        """Проверка пароля"""
        return check_password_hash(self.password_hash, password)

    def to_dict(self):
        """Сериализация пользователя в словарь"""
        return {
            'id': self.id,
            'username': self.username,
            'role': self.role,
            'email': self.email,
            'created_at': self.created_at.isoformat() if self.created_at else None
        }

    def __repr__(self):
        return f'<User {self.username}>'

class UserRepository:
    """Репозиторий для работы с пользователями в БД"""
    
    @staticmethod
    def find_by_username(username):
        """Найти пользователя по имени"""
        return User.query.filter_by(username=username).first()
    
    @staticmethod
    def find_by_id(user_id):
        """Найти пользователя по ID"""
        return User.query.get(user_id)
    
    @staticmethod
    def create_user(username, password, email=None, role='user'):
        """Создать нового пользователя"""
        if UserRepository.find_by_username(username):
            return None, 'Username already exists'
        
        if email and User.query.filter_by(email=email).first():
            return None, 'Email already exists'
        
        user = User(username=username, email=email, role=role)
        user.set_password(password)
        
        return user, None
    
    @staticmethod
    def get_all_users():
        """Получить всех пользователей"""
        return User.query.all()
    
    @staticmethod
    def update_user_password(user_id, new_password):
        """Обновить пароль пользователя"""
        user = UserRepository.find_by_id(user_id)
        if user:
            user.set_password(new_password)
            return user, None
        return None, 'User not found'