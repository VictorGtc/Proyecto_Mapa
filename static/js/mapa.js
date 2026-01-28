// --- 1. CONFIGURACIÓN INICIAL DEL MAPA ---
var map = L.map('map').setView([-1.8312, -78.1834], 6);
L.tileLayer('https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png', {
    attribution: '© OpenStreetMap contributors'
}).addTo(map);

var markerOrigen, markerDestino, rutaActual;

// --- 2. LÓGICA DE CLIC EN EL MAPA ---
map.on('click', function(e) {
    const lat = e.latlng.lat.toFixed(6);
    const lng = e.latlng.lng.toFixed(6);
    const coordsStr = `${lat}, ${lng}`;

    const inputOrigen = document.getElementById('origin-input');
    const inputDestino = document.getElementById('destination-input');

    if (!inputOrigen.value) {
        inputOrigen.value = coordsStr;
        if (markerOrigen) map.removeLayer(markerOrigen);
        markerOrigen = L.marker(e.latlng).addTo(map).bindPopup("Origen seleccionado").openPopup();
    } 
    else if (!inputDestino.value) {
        inputDestino.value = coordsStr;
        if (markerDestino) map.removeLayer(markerDestino);
        markerDestino = L.marker(e.latlng).addTo(map).bindPopup("Destino seleccionado").openPopup();
    } 
    else {
        inputOrigen.value = coordsStr;
        inputDestino.value = "";
        if (markerOrigen) map.removeLayer(markerOrigen);
        if (markerDestino) map.removeLayer(markerDestino);
        if (rutaActual) map.removeLayer(rutaActual);
        markerOrigen = L.marker(e.latlng).addTo(map).bindPopup("Nuevo Origen").openPopup();
    }
});

// --- 3. FUNCIÓN PARA REFRESCAR CONTENIDO (SIN RECARGAR PÁGINA) ---
function refrescarContenidoVisual() {
    // Refrescar la tabla de historial
    fetch('/obtener-historial-json')
        .then(res => res.json())
        .then(data => {
            const tbody = document.querySelector('#accordionHistorial table tbody');
            if (tbody) {
                tbody.innerHTML = ''; 
                data.rutas.forEach(r => {
                    tbody.innerHTML += `
                        <tr>
                            <td class="ps-3">${r.origen}</td>
                            <td>${r.destino}</td>
                            <td><span class="badge badge-distancia">${r.distancia}</span></td>
                            <td class="small text-muted">${r.fecha}</td>
                        </tr>`;
                });
            }
        });

    // Refrescar el Grafo visualmente
    fetch('/obtener-grafo-json')
        .then(res => res.json())
        .then(data => {
            if (data.nodes && data.nodes.length > 0) {
                nodosDataSet.update(data.nodes);
                aristasDataSet.update(data.edges);
            }
        });
}

// --- 4. FUNCIÓN PARA GUARDAR EN BASE DE DATOS ---
function guardarEnBaseDatos(o, d, dist) {
    fetch('/guardar-rutas', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ origen: o, destino: d, distancia: dist })
    })
    .then(response => response.json())
    .then(data => {
        console.log("Guardado en historial correctamente.");
        refrescarContenidoVisual(); // Actualiza historial y grafo al instante
    });
}

// --- 5. FUNCIÓN PARA RESALTAR DIJKSTRA EN EL GRAFO ---
function resaltarDijkstraEnGrafo(o, d) {
    fetch('/calcular-ruta-corta', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ origen: o, destino: d })
    })
    .then(response => response.json())
    .then(data => {
        if (data.status === 'success' && data.ruta.length > 0) {
            let rutaNodos = data.ruta;

            // Resetear colores (Gris para destacar el nuevo camino)
            let updateNodos = nodosDataSet.get().map(n => ({ 
                id: n.id, 
                color: { background: '#d3d3d3', border: '#a9a9a9' } 
            }));
            let updateAristas = aristasDataSet.get().map(e => ({ 
                id: e.id, 
                color: { color: '#d3d3d3' }, 
                width: 1 
            }));

            // Resaltar la ruta óptima en Naranja
            rutaNodos.forEach(nodoId => {
                updateNodos.push({ 
                    id: nodoId, 
                    color: { background: '#ff5722', border: '#bf360c' },
                    font: { color: '#bf360c', weight: 'bold' }
                });
            });

            // Resaltar las conexiones
            for (let i = 0; i < rutaNodos.length - 1; i++) {
                let u = rutaNodos[i];
                let v = rutaNodos[i+1];
                let arista = aristasDataSet.get({
                    filter: function (item) {
                        return (item.from === u && item.to === v) || (item.from === v && item.to === u);
                    }
                })[0];
                if (arista) {
                    updateAristas.push({ id: arista.id, color: { color: '#ff5722' }, width: 5 });
                }
            }

            nodosDataSet.update(updateNodos);
            aristasDataSet.update(updateAristas);
        }
    })
    .catch(err => console.log("Error al resaltar Dijkstra:", err));
}

// --- 6. FUNCIÓN PRINCIPAL DE CÁLCULO ---
async function calcularRuta() {
    const origenTexto = document.getElementById('origin-input').value;
    const destinoTexto = document.getElementById('destination-input').value;
    const modoViaje = document.getElementById('travel-mode').value;

    if (!origenTexto || !destinoTexto) {
        alert("Por favor, completa los campos o haz clic en el mapa");
        return;
    }

    try {
        // 1. Geocoding
        const resO = await fetch(`https://nominatim.openstreetmap.org/search?format=json&q=${origenTexto}`);
        const dataO = await resO.json();
        const resD = await fetch(`https://nominatim.openstreetmap.org/search?format=json&q=${destinoTexto}`);
        const dataD = await resD.json();

        if (!dataO[0] || !dataD[0]) { alert("Ubicación no encontrada"); return; }

        const p1 = [dataO[0].lat, dataO[0].lon];
        const p2 = [dataD[0].lat, dataD[0].lon];

        // Normalización: Extraemos solo el nombre de la ciudad/lugar para el grafo
        const nombreO = dataO[0].display_name.split(',')[0];
        const nombreD = dataD[0].display_name.split(',')[0];

        // 2. Marcadores
        if (markerOrigen) map.removeLayer(markerOrigen);
        if (markerDestino) map.removeLayer(markerDestino);
        markerOrigen = L.marker(p1).addTo(map).bindPopup("Origen: " + nombreO).openPopup();
        markerDestino = L.marker(p2).addTo(map).bindPopup("Destino: " + nombreD);

        // 3. Ruta OSRM
        const resR = await fetch(`https://router.project-osrm.org/route/v1/${modoViaje}/${p1[1]},${p1[0]};${p2[1]},${p2[0]}?overview=full&geometries=geojson`);
        const dataR = await resR.json();

        if (dataR.routes && dataR.routes[0]) {
            const ruta = dataR.routes[0];
            const distKm = (ruta.distance / 1000).toFixed(2);
            
            let seg;
            if (modoViaje === 'walking') seg = ruta.distance / 1.38; 
            else if (modoViaje === 'cycling') seg = ruta.distance / 4.16; 
            else seg = ruta.duration; 

            const h = Math.floor(seg / 3600);
            const m = Math.floor((seg % 3600) / 60);
            const tiempoTxt = h > 0 ? `${h}h ${m}min` : `${m}min`;

            // 4. Actualizar Panel
            const iconos = { driving: '🚗', walking: '🚶', cycling: '🚴' };
            const colores = { driving: '#2980b9', walking: '#27ae60', cycling: '#f39c12' };
            
            document.getElementById('result-icon').innerText = iconos[modoViaje];
            document.getElementById('result-text').innerHTML = `Distancia: <strong>${distKm} km</strong> | Tiempo: <strong>${tiempoTxt}</strong>`;
            document.getElementById('result-panel').classList.remove('d-none');

            // 5. Dibujar Ruta en el Mapa
            if (rutaActual) map.removeLayer(rutaActual);
            rutaActual = L.geoJSON(ruta.geometry, {
                style: { color: colores[modoViaje], weight: 6, opacity: 0.8 }
            }).addTo(map);
            map.fitBounds(rutaActual.getBounds());

            // 6. Guardar y Resaltar (Usando nombres limpios)
            guardarEnBaseDatos(nombreO, nombreD, `${distKm} km (${tiempoTxt})`);
            resaltarDijkstraEnGrafo(nombreO, nombreD);
        }
    } catch (e) { console.log("Error en el cálculo:", e); }
}

// --- 7. EVENT LISTENERS ---
document.getElementById('calculate-btn').addEventListener('click', calcularRuta);