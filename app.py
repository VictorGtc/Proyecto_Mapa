from flask import Flask
from flask_login import LoginManager
from config import Config
from extention import db


from routes.auth_routes import auth_bp
from routes.mapa_route import map_bp
from routes.admin_routes import admin_bp

app= Flask(__name__)


app.config.from_object(Config)

db.init_app(app)
app.register_blueprint(auth_bp)
app.register_blueprint(map_bp)
app.register_blueprint(admin_bp)

#Se crea una instancia o gestor de logeo el cual va a controlar el ingreso y salida de ususarios 

login_manager=LoginManager()
login_manager.init_app(app)
login_manager.login_view='auth.login' #En caso de ingreso sin credenciales, lo redirige a la pagina principal

with app.app_context():
    db.create_all()
    print("¡¡Conexion exitosa!! Se ha creado en el puerto 3307 ")


# Se lo usara para mantener viva el inicio de sesion

#usamos para saber quien es el que esta en nuestro sistema
@login_manager.user_loader # se encarga de traer toda la informacion del usuario de la base de datos paa el logeo
def load_user(user_id):
    from Models.modelos import usuarios # trae la tabla en donde se debe buscar
    return usuarios.query.get(int(user_id)) #en este caso, el query.get es una funcino de sqlarchemy


if __name__=='__main__':
    app.run(debug=True)