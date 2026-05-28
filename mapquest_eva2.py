import requests

main_api = "https://graphhopper.com/api/1/route?"
geocode_api = "https://graphhopper.com/api/1/geocode?"
key = "4ad8de29-9e1c-4d1c-a894-0cf0f23f6776"

def geocode(city):
    url = geocode_api + "q=" + city + "&locale=es&limit=1&key=" + key
    data = requests.get(url).json()
    if data.get("hits") and len(data["hits"]) > 0:
        point = data["hits"][0]["point"]
        name = data["hits"][0].get("name", city)
        return point["lat"], point["lng"], name
    return None, None, None

while True:
    orig = input("Ciudad de Origen: ")
    if orig.lower() == "q":
        break
    dest = input("Ciudad de Destino: ")
    if dest.lower() == "q":
        break

    lat1, lng1, name1 = geocode(orig)
    lat2, lng2, name2 = geocode(dest)

    if lat1 is None or lat2 is None:
        print("**********************************************")
        print("Error: No se encontro una o ambas ciudades.")
        print("**********************************************\n")
        continue

    url = (main_api + "point=" + str(lat1) + "," + str(lng1)
           + "&point=" + str(lat2) + "," + str(lng2)
           + "&vehicle=car&locale=es&instructions=true&key=" + key)

    json_data = requests.get(url).json()

    if "paths" in json_data and len(json_data["paths"]) > 0:
        path = json_data["paths"][0]

        # Distancia en kilometros (API devuelve metros)
        km = path["distance"] / 1000.0

        # Duracion (API devuelve milisegundos)
        total_seconds = path["time"] // 1000
        hours = total_seconds // 3600
        minutes = (total_seconds % 3600) // 60
        seconds = total_seconds % 60

        # Combustible estimado (8 litros por cada 100 km)
        fuel_ltr = km * 8.0 / 100.0

        print("\nURL: " + url)
        print("\n=============================================")
        print("Direcciones de " + name1 + " a " + name2)
        print("Duracion del viaje: {:02d} horas, {:02d} minutos, {:02d} segundos".format(
            int(hours), int(minutes), int(seconds)))
        print("Kilometros:         {:.2f}".format(km))
        print("Combustible (Ltr):  {:.2f}".format(fuel_ltr))
        print("=============================================")

        # Narrativa del viaje
        print("\nNarrativa del viaje:")
        if "instructions" in path:
            for step in path["instructions"]:
                dist_km = step["distance"] / 1000.0
                print(step["text"] + " ({:.2f} km)".format(dist_km))

        print("=============================================\n")
    else:
        print("**********************************************")
        msg = json_data.get("message", "Error desconocido")
        print("Error: " + msg)
        print("**********************************************\n")
