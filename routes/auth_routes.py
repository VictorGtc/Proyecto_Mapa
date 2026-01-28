from flask import Blueprint,render_template, request, redirect, url_for, flash    
from flask_login import LoginManager, login_user, logout_user, login_required, current_user
from werkzeug.security import generate_password_hash, check_password_hash
from Models.modelos import db

auth_bp = Blueprint('auth', __name__)

@auth_bp.route('/registro', methods=['GET','POST']) #el get solo nos permite ver la pagina principal y el post es para registrarse 
def registro():
    if request.method=='POST': # esta parte se representa el boton de creacion de nuevo ususario
        nombre=request.form.get('nombre')  #trae los datos del html para guardar en la base de datos
        email=request.form.get('email')
        password=request.form.get('password')
        rol=request.form.get('rol')

        from Models.modelos import usuarios

        pass_encriptado=generate_password_hash(password)
        nuevo_usuario=usuarios(nombre=nombre,email=email,password=pass_encriptado,rol=rol)

        db.session.add(nuevo_usuario)
        db.session.commit()
        return redirect(url_for('auth.login'))
    return render_template('registro.html')

@auth_bp.route('/login',methods=['GET','POST'])
def login():
    if request.method=='POST':
        email=request.form.get('email')
        password=request.form.get('password')

        from Models.modelos import usuarios
        user=usuarios.query.filter_by(email=email).first()
        
        if user and check_password_hash(user.password,password):
            login_user(user)

            if user.rol  == 'admin':
                return redirect(url_for('admin.panel_admin'))
            else:
                return redirect(url_for('map.bienvenida'))
            
        flash('Correo o contraseña incorrecta')
    return render_template('login.html')

@auth_bp.route('/logout')
@login_required
def logout():
    logout_user()
    return redirect(url_for('auth.login'))
