import os
class Config:
    # La direccion de donde esta la base de datos
    SQLALCHEMY_DATABASE_URI= 'mysql+pymysql://root:@localhost:3307/proyecto_mapas'
    # Apagamos el monitoreo de cambios en la base de datos para poder ahorrar recursos
    SQLALCHEMY_TRACK_MODIFICATIONS= False
    # Es la clave para encriptar los datos del usuario
    SECRET_KEY='proyecto_mapas_muy_seguro_2026'
    MYSQL_HOST = 'localhost'
    MYSQL_USER = 'root'
    MYSQL_PASSWORD = '' 
    MYSQL_DB = 'proyecto_mapas' 
    MYSQL_PORT = 3307 #






