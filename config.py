import os

class Config:

    # Esta en la api de google maps que usaremos para mostrar el mapa en pantalla
    GOOGLE_MAPS_API_KEY='AIzaSyC4B6qRWIvp8vVCnZ6HaUaGDu6IXOGpCgQ'

    # La direccion de donde esta la base de datos
    SQLALCHEMY_DATABASE_URI= 'mysql+pymysql://root:@localhost:3307/proyecto_mapas'

    # Apagamos el monitoreo de cambios en la base de datos para poder ahorrar recursos
    SQLALCHEMY_TRACK_MODIFICATIONS= False

    # Es la clave para encriptar los datos del usuario
    SECRET_KEY='proyecto_mapas_muy_seguro_2026'





