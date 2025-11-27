from flask_sqlalchemy import SQLAlchemy
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy import String, DateTime, Integer, ForeignKey, Text
from sqlalchemy.orm import relationship
import uuid
from datetime import datetime
import enum

db = SQLAlchemy()

def generate_uuid():
    return str(uuid.uuid4())

class ShiftStatus(enum.Enum):
    PLANNED = 'PLANNED'
    ACTIVE = 'ACTIVE'
    COMPLETED = 'COMPLETED'
    CANCELLED = 'CANCELLED'

class QueueStatus(enum.Enum):
    QUEUED_UP = 'QUEUED_UP'
    IN_PROGRESS = 'IN_PROGRESS'
    COMPLETED = 'COMPLETED'
    CANCELLED = 'CANCELLED'

class MedicalOffice(db.Model):
    __tablename__ = 'medical_office'
    
    id = db.Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4, unique=True)
    number = db.Column(String(10), nullable=False)
    
    # Relationships
    shifts = relationship("Shift", back_populates="medical_office")

class Role(db.Model):
    __tablename__ = 'roles'
    
    id = db.Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4, unique=True)
    name = db.Column(String(50), nullable=False)
    
    # Relationships
    employee_roles = relationship("EmployeeRole", back_populates="role")

class Employee(db.Model):
    __tablename__ = 'employees'
    
    id = db.Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    first_name = db.Column(String(50), nullable=False)
    last_name = db.Column(String(50), nullable=False)
    patronymic = db.Column(String(50))
    
    # Relationships
    shifts = relationship("Shift", back_populates="doctor")

class EmployeeRole(db.Model):
    __tablename__ = 'employees_roles'
    
    id = db.Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4, unique=True)
    employee_id = db.Column(UUID(as_uuid=True), ForeignKey('auth_data.employee_id'), nullable=False)
    role_id = db.Column(UUID(as_uuid=True), ForeignKey('roles.id'), nullable=False)
    
    # Relationships
    role = relationship("Role", back_populates="employee_roles")
    auth_data = relationship("AuthData", back_populates="employee_roles")

class Shift(db.Model):
    __tablename__ = 'shifts'
    
    id = db.Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4, unique=True)
    doctor_id = db.Column(UUID(as_uuid=True), ForeignKey('employees.id'), nullable=False)
    medical_office_id = db.Column(UUID(as_uuid=True), ForeignKey('medical_office.id'), nullable=False)
    planed_start_timestamp = db.Column(DateTime(timezone=True), nullable=False)
    planed_end_timestamp = db.Column(DateTime(timezone=True), nullable=False)
    actual_start_timestamp = db.Column(DateTime(timezone=True))
    actual_end_timestamp = db.Column(DateTime(timezone=True))
    status = db.Column(String(20), nullable=False, default=ShiftStatus.PLANNED.value)
    
    # Relationships
    doctor = relationship("Employee", back_populates="shifts")
    medical_office = relationship("MedicalOffice", back_populates="shifts")
    patient_queues = relationship("PatientQueue", back_populates="shift")

class PatientQueue(db.Model):
    __tablename__ = 'patient_queue'
    
    id = db.Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4, unique=True)
    shift_id = db.Column(UUID(as_uuid=True), ForeignKey('shifts.id'), nullable=False)
    planed_date_time = db.Column(DateTime(timezone=True))
    actual_start_timestamp = db.Column(DateTime(timezone=True))
    actual_end_timestamp = db.Column(DateTime(timezone=True))
    ticket_number = db.Column(String(3), nullable=False)
    priority = db.Column(Integer, nullable=False)
    status = db.Column(String(20), nullable=False, default=QueueStatus.QUEUED_UP.value)
    
    # Relationships
    shift = relationship("Shift", back_populates="patient_queues")

class AuthData(db.Model):
    __tablename__ = 'auth_data'
    
    id = db.Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4, unique=True)
    employee_id = db.Column(UUID(as_uuid=True), nullable=False, unique=True)
    username = db.Column(String(30), nullable=False, unique=True)
    password = db.Column(String(500), nullable=False)
    
    # Relationships
    employee_roles = relationship("EmployeeRole", back_populates="auth_data")

    def getUserRoles(self):
        """
        Получает список ролей пользователя по employee_id
        """
        try:
            roles = Role.query\
                .join(EmployeeRole, Role.id == EmployeeRole.role_id)\
                .filter(EmployeeRole.employee_id == self.employee_id)\
                .all()
            
            return [role.name for role in roles]
        except Exception as e:
            print(f"Error getting user roles: {str(e)}")
            return []