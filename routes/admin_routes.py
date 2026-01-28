from flask import Blueprint, render_template, redirect, url_for, flash, request
from flask_login import login_required, current_user
from extention import db 
from Models.modelos import usuarios

admin_bp = Blueprint('admin',__name__)
@admin_bp.route('/admin')
@login_required
def panel_admin():
    if current_user.rol!='admin':
        return 'Acceso denegado: No eres administrador',403
    db.session.remove()
    sql=db.text("""
        SELECT  u.nombre, r.origen, r.destino, r.distancia, r.fecha, r.id
        FROM historialusuario r
        join usuarios u ON r.usuario_id=u.id
        ORDER BY u.nombre ASC, r.fecha DESC 
""")
    result=db.session.execute(sql)
    historial_raw=result.fetchall()


    historial_agrupado={}
    for registro in historial_raw:
        nombre_usuario=registro[0]
        if nombre_usuario not in historial_agrupado:
            historial_agrupado[nombre_usuario]=[]
        historial_agrupado[nombre_usuario].append(registro)
    return render_template ('admin.html',historial=historial_agrupado)

@admin_bp.route('/admin/usuarios')
@login_required
def gestion_usuarios():
    
    if current_user.rol!='admin':
        return 'Acceso denegado', 403
    db.session.expire_all()
    lista_usuarios=usuarios.query.all()
    return render_template('usuarios_admin.html',usuarios=lista_usuarios)

@admin_bp.route('/eliminar-usuario/<int:id>')
@login_required
def eliminar_usuario(id):
    if current_user.rol!='admin':
        return 'Acceso denegado', 403
    if id==current_user.id:
        flash('No puedes borrar tu propia cuenta administrativa')
        return redirect(url_for('admin.gestion_usuarios'))
    try:
        db.session.remove()
        db.session.execute(db.text("DELETE FROM historialusuario WHERE id= :id"),{'id':id})
        user_to_delete=usuarios.query.get(id)
        if user_to_delete:
            db.session.delete(user_to_delete)
            db.session.commit()
        flash ('Registro eliminado')
    except Exception as e:
        db.session.rollback()
        flash("Hubo un error al eliminar")

    return redirect(url_for('admin.gestion_usuarios'))

@admin_bp.route('/editar-usuario', methods=['POST'])
@login_required
def editar_usuario():
    if current_user.rol != 'admin': return 'Acceso denegado', 403
    
    user_id=request.form.get('id')
    user=usuarios.query.get(int(user_id))
    if user:
        user.nombre = request.form.get('nombre')
        user.email = request.form.get('email')
        user.rol = request.form.get('rol')
        try:
            db.session.commit()
            flash("Usuario actualizado con exito")
        except Exception as e:
            db.session.rollback()
            flash("Erro al actualizar usuarios")
    return redirect(url_for('admin.gestion_usuarios'))

@admin_bp.route('/eliminar-ruta/<int:id>')
@login_required
def eliminar_ruta(id):
    if current_user.rol!='admin':
        flash("No tiene permiso para realizar esta accion")
        return redirect(url_for('admin.panel_admin'))
    
    try:
        db.session.execute(db.text("DELETE FROM historialusuario WHERE id= :id"),{'id':id})
        db.session.commit()
        flash ("Registro eliminado")
    except Exception as e:
        db.session.rollback()
        flash("Hubo un error al eliminar")
    return redirect(url_for('admin.panel_admin'))
