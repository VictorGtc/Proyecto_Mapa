import heapq
from Models.modelos import historialusuario

def generar_grafo_para_usuario(usuario_id):
    """
    Obtiene datos de la DB y limpia duplicados para un grafo ordenado.
    """
    # Traemos el historial ordenado por fecha descendente
    rutas_usuario = historialusuario.query.filter_by(usuario_id=usuario_id).order_by(historialusuario.fecha.desc()).all()
    
    nodos = []
    conexiones = []
    nodos_vistos = set()
    conexiones_vistas = set() # Para evitar las múltiples flechas

    for reg in rutas_usuario:
        # 1. Crear Nodos únicos
        if reg.origen not in nodos_vistos:
            nodos.append({'id': reg.origen, 'label': reg.origen})
            nodos_vistos.add(reg.origen)
        if reg.destino not in nodos_vistos:
            nodos.append({'id': reg.destino, 'label': reg.destino})
            nodos_vistos.add(reg.destino)

        # 2. Crear Arista única entre origen y destino
        # Usamos un identificador único para la pareja de ciudades
        par_ciudades = tuple(sorted((reg.origen, reg.destino)))
        
        if par_ciudades not in conexiones_vistas:
            try:
                # Limpiamos el texto de distancia para el algoritmo
                distancia_limpia = float(reg.distancia.split()[0])
            except (ValueError, IndexError, AttributeError):
                distancia_limpia = 0.0

            conexiones.append({
                'from': reg.origen,
                'to': reg.destino,
                'label': f"{reg.distancia}", # Texto descriptivo
                'value': distancia_limpia,
                'arrows': 'to' # Flecha en una sola dirección
            })
            conexiones_vistas.add(par_ciudades)

    return {'nodes': nodos, 'edges': conexiones}

def dijkstra(grafo, inicio, fin):
    """
    Algoritmo Dijkstra matemático puro.
    """
    distancias = {nodo: float('infinity') for nodo in grafo}
    distancias[inicio] = 0
    caminos = {nodo: None for nodo in grafo}
    prioridad = [(0, inicio)]

    while prioridad:
        distancia_actual, nodo_actual = heapq.heappop(prioridad)

        if distancia_actual > distancias.get(nodo_actual, float('inf')):
            continue
        if nodo_actual == fin:
            break

        if nodo_actual in grafo:
            for vecino, peso in grafo[nodo_actual].items():
                distancia = distancia_actual + peso
                if distancia < distancias.get(vecino, float('inf')):
                    distancias[vecino] = distancia
                    caminos[vecino] = nodo_actual
                    heapq.heappush(prioridad, (distancia, vecino))

    ruta = []
    actual = fin
    while actual is not None:
        ruta.insert(0, actual)
        actual = caminos.get(actual)

    if ruta and ruta[0] != inicio:
        return [], float('inf')
        
    return ruta, distancias.get(fin, float('inf'))