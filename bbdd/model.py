from flask_sqlalchemy import SQLAlchemy
from flask_login import UserMixin

db = SQLAlchemy()

class Usuario(db.Model, UserMixin):
    __tablename__ = "usuario"
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(50), unique=True, nullable=False)
    password = db.Column(db.String(100), nullable=False)

class Departamento(db.Model):
    __tablename__ = "departamento"
    id = db.Column(db.Integer, primary_key=True)
    nombre = db.Column(db.String(50), nullable=False)
    empleados = db.relationship("Empleado", back_populates="departamento")

class Empleado(db.Model):
    __tablename__ = "empleado"
    id = db.Column(db.Integer, primary_key=True)
    nombre = db.Column(db.String(100), nullable=False)
    email = db.Column(db.String(100), unique=True, nullable=False)
    dept_id = db.Column(db.Integer, db.ForeignKey('departamento.id'), nullable=False)
    
    departamento = db.relationship("Departamento", back_populates="empleados")
    dispositivos = db.relationship("Dispositivo", back_populates="propietario")

class Dispositivo(db.Model):
    __tablename__ = "dispositivo"
    id = db.Column(db.Integer, primary_key=True)
    tipo = db.Column(db.String(50), nullable=False)
    marca = db.Column(db.String(50), nullable=False)
    empleado_id = db.Column(db.Integer, db.ForeignKey('empleado.id'), nullable=False)
    
    propietario = db.relationship("Empleado", back_populates="dispositivos")