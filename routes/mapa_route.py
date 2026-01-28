from extention import db
from Models.modelos import historialusuario

from logic.grafo_logica import generar_grafo_para_usuario
from flask import Blueprint, render_template, request, jsonify
from flask_login import login_required, current_user


import json
import networkx as nx 



map_bp=Blueprint('map',__name__)


@map_bp.route('/')
@login_required
def bienvenida():
    return render_template('bienvenida.html')


@map_bp.route('/mapa')
@login_required
def index():

    db.session.remove()
    rutas_ususario=historialusuario.query.filter_by(usuario_id=current_user.id).all()

    nodos=[]
    conexiones=[]
    nodos_vistos=set()
    for reg in rutas_ususario:
        if reg.origen not in nodos_vistos:
            nodos.append({'id':reg.origen,'label':reg.origen})
            nodos_vistos.add(reg.origen)
        if reg.destino not in nodos_vistos:
            nodos.append({'id':reg.destino,'label':reg.destino})
            nodos_vistos.add(reg.destino)

        conexiones.append({
            'from': reg.origen,
            'to': reg.destino,
            'label': f'{reg.distancia} km'
        })
    grafo_data=json.dumps({'nodes':nodos,'edges':conexiones})
    # Solo pasamos las rutas al HTML
    return render_template('index.html',  grafo_json=grafo_data,rutas=rutas_ususario)

@map_bp.route("/guardar-rutas",methods=['POST'])
@login_required
def guardar_rutas():
    data=request.get_json()
    origen=data.get('origen'),
    destino=data.get('destino'),
    distancia=data.get('distancia'),
    try:
        nueva_ruta=historialusuario(
            origen=origen,
            destino=destino,
            distancia=distancia,
            usuario_id=current_user.id)
        
        db.session.add(nueva_ruta)
        db.session.commit()

        return jsonify({"status":"success","message":"Ruta guardada en el historial"})
    except Exception as e:
        db.session.rollback()
        print(f"Error al guardar rutas:{e}")
        return jsonify({"status": "error", "message": "No se pudo guardar las rutas!"}),500



@map_bp.route('/calcular-ruta-corta', methods=['POST'])
@login_required
def calcular_ruta_corta():
    data = request.get_json()
    origen_buscado = data.get('origen')
    destino_buscado = data.get('destino')

    # 1. Construir el diccionario de distancias que necesita Dijkstra
    # Usamos historialusuario que es el nombre real de tu clase
    rutas_db = historialusuario.query.filter_by(usuario_id=current_user.id).all()
    
    grafo_algoritmo = {}
    for r in rutas_db:
        if r.origen not in grafo_algoritmo: grafo_algoritmo[r.origen] = {}
        # Limpiamos el texto de distancia (ej: "10.5 km" -> 10.5)
        try:
            dist_num = float(r.distancia.split()[0])
            grafo_algoritmo[r.origen][r.destino] = dist_num
        except:
            continue

    try:
        # 2. Llamar a dijkstra con los 3 argumentos (grafo, inicio, fin)
        # Importante: dijkstra devuelve (ruta, distancia)
        ruta_nodos, _ = nx(grafo_algoritmo, origen_buscado, destino_buscado)
        
        if not ruta_nodos:
            return jsonify({"status": "error", "message": "No hay camino"}), 400

        return jsonify({
            "status": "success",
            "ruta": ruta_nodos
        })
    except Exception as e:
        return jsonify({"status": "error", "message": str(e)}), 400

@map_bp.route('/obtener-historial-json')
@login_required
def obtener_historial_json():
    # Usamos 'usuario_id' que es el nombre en tu modelo historialusuario
    rutas_db = historialusuario.query.filter_by(usuario_id=current_user.id).order_by(historialusuario.fecha.desc()).all()
    
    lista_rutas = []
    for r in rutas_db:
        lista_rutas.append({
            'origen': r.origen,
            'destino': r.destino,
            'distancia': r.distancia,
            'fecha': r.fecha.strftime('%d/%m/%Y %H:%M') if r.fecha else 'N/A'
        })
    
    return jsonify({'rutas': lista_rutas})

@map_bp.route('/obtener-grafo-json')
@login_required
def obtener_grafo_json():
    # Esta función ahora recibirá los datos frescos de la lógica
    grafo_data = generar_grafo_para_usuario(current_user.id)
    return jsonify(grafo_data)