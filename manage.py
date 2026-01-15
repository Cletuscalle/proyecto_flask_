from app import app
from bbdd.model import db, Departamento
import os

def create_tables():
    with app.app_context():
        db.create_all()
        print("Tablas creadas.")

def drop_tables():
    with app.app_context():
        db.drop_all()
        print("Base de datos borrada.")

def add_data_tables():
    with app.app_context():
        departamentos = [
            Departamento(nombre='Sistemas'),
            Departamento(nombre='Redes'),
            Departamento(nombre='Desarrollo'),
            Departamento(nombre='Seguridad')
        ]
        db.session.add_all(departamentos)
        db.session.commit()
        print("Departamentos insertados.")

if __name__ == '__main__':
    drop_tables()
    create_tables()
    add_data_tables()