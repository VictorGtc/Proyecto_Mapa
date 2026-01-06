from flask_sqlalchemy import SQLAlchemy
from flask_login import UserMixin

db=SQLAlchemy()

class usuarios(db.Model,UserMixin):
    __tablename__='usuarios'

    id=db.Column(db.Integer,primary_key=True)
    nombre=db.Column(db.String(100),nullable=False)
    password=db.Column(db.String(255),nullable=False)
    rol=db.Column(db.String(20),default='usuarios')

class registrorutas(db.Model):
    __tablename__='rutas_guardadas'
    id = db.Column(db.Integer, primary_key=True)
    origen = db.Column(db.String(200), nullable=False)
    destino = db.Column(db.String(200), nullable=False)
    distancia = db.Column(db.String(50))
    usuario_id = db.Column(db.Integer, db.ForeignKey('usuarios.id'))