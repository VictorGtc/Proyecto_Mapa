let directionsService;
let directionsRenderer;

// 1. Esta función se ejecuta sola gracias al callback en tu HTML
function initMap() {
    // Creamos el mapa centrado en una ubicación (ej. Ciudad de México)
    map = new google.maps.Map(document.getElementById("map"), {
        zoom: 7,
        center: { lat: 19.4326, lng: -99.1332 },
    });

    // Herramientas de Google para calcular y dibujar rutas
    directionsService = new google.maps.DirectionsService();
    directionsRenderer = new google.maps.DirectionsRenderer();
    
    // Le decimos a las herramientas que dibujen el resultado en NUESTRO mapa
    directionsRenderer.setMap(map);
}

// 2. Esta función se activa cuando el usuario hace clic en el botón
function calcularRuta() {
    const origen = document.getElementById("origen").value;
    const destino = document.getElementById("destino").value;

    if (origen === "" || destino === "") {
        alert("Por favor, ingresa un origen y un destino");
        return;
    }

    const request = {
        origin: origen,
        destination: destino,
        travelMode: google.maps.TravelMode.DRIVING // Ruta para coche
    };

    // Pedimos a Google que calcule la ruta
    directionsService.route(request, (result, status) => {
        if (status === "OK") {
            // Si todo está bien, dibujamos la línea azul en el mapa
            directionsRenderer.setDirections(result);
            
            // Extraemos la distancia (ej. "150 km") para usarla luego
            const distancia = result.routes[0].legs[0].distance.text;
            console.log("Distancia calculada: " + distancia);
        } else {
            alert("No se pudo calcular la ruta: " + status);
        }
    });
}