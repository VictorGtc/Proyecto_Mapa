from flask import Flask, render_template, request, redirect, url_for, flash
from flask_login import LoginManager, login_user, logout_user, login_requirede, current_user
from werkzeug.security import generate_password_hash, check_password_hash
from config import Config
from Models.modelos import db

app= Flask(__name__)
app.config.from_object(Config)
db.init_app(app)

#Se crea una instancia o gestor de logeo el cual va a controlar el ingreso y salida de ususarios 

login_manager=LoginManager()
login_manager.init_app(app)
login_manager.login_view='login' #En caso de ingreso sin credenciales, lo redirige a la pagina principal

with app.app_context():
    db.create_all()
    print("¡¡Conexion exitosa!! Se ha creado en el puerto 3307 ")

@login_manager.user_loader
def load_user(user_id):
    from Models.modelos import usuarios
    return usuarios.query.get(int(user_id))

@app.route('/registro', methods=['GET','POST'])
def registro():
    if request.method=='POST':
        nombre=request.form.get('nombre')
        email=request.form.get('email')
        password=request.form.get('password')
        rol=request.form.get('rol')
        
        from Models.modelos import usuarios

        pass_encriptado=generate_password_hash(password)
        nuevo_usuario=usuarios(nombre=nombre,email=email,password=pass_encriptado,rol=rol)

        db.session.add(nuevo_usuario)
        db.session.commit()
        return redirect(url_for('login'))
    return render_template('registro.html')

@app.route('/login',methods=['GET','POST'])
def login():
    if request.method=='POST':
        email=request.form.get('email')
        password=request.form.get('password')

        from Models.modelos import usuarios
        user=usuarios.query.filter_by(email=email).first()
        
        if user and check_password_hash(user.password,password):
            login_user(user)

            if user.rol  == 'admin':
                return redirect(url_for('panel_admin'))
            else:
                return redirect(url_for('index'))
            
        flash('Correo o contraseña incorrecta')
    return render_template('login.html')


@app.route('/')
def test():
    return render_template('index.html')

if __name__=='__main__':
    app.run(debug=True)