from flask_sqlalchemy import SQLAlchemy
from flask_login import UserMixin
from datetime import datetime
from extention import db
# usamos dc.model con el fin de dar a dar a conocer que es una tabla de de SQL
class usuarios(db.Model,UserMixin): #el usermixin se lo utiliza para validar a los usuarios para que pueda logear
    __tablename__='usuarios'

    id=db.Column(db.Integer,primary_key=True)
    nombre=db.Column(db.String(100),nullable=False)
    email=db.Column(db.String(100), unique=True, nullable=False)
    password=db.Column(db.String(255),nullable=False)
    rol=db.Column(db.String(20),default='usuario')
    rutas=db.relationship('historialusuario',backref='propietario',lazy=True)

class historialusuario(db.Model):
    __tablename__='historialusuario'
    id = db.Column(db.Integer, primary_key=True)
    origen = db.Column(db.String(200), nullable=False)
    destino = db.Column(db.String(200), nullable=False)
    distancia = db.Column(db.String(50))
    fecha=db.Column(db.DateTime, default=datetime.utcnow)
    usuario_id = db.Column(db.Integer, db.ForeignKey('usuarios.id'),nullable=False)
    
