import csv
import os
from datetime import datetime

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
ARCHIVO_VENTAS = os.path.join(BASE_DIR, "historial_ventas.csv")

def _escribir_linea(datos):
    existe = os.path.exists(ARCHIVO_VENTAS)
    try:
        with open(ARCHIVO_VENTAS, 'a', newline='', encoding='utf-8') as f:
            writer = csv.writer(f, delimiter=';') 
            if not existe: 
                writer.writerow(["Fecha", "Sala", "Pelicula", "Hora", "Asiento", "Cliente", "Cedula", "Tipo", "Monto"])
            writer.writerow(datos)
        return True
    except Exception as e:
        print(f"Error escribiendo historial: {e}")
        return False

def registrar_venta(pelicula, asiento, nombre, cedula):
    fecha = datetime.now().strftime("%d/%m/%Y %H:%M:%S")
    titulo = pelicula.get('titulo', '-')
    sala_id = pelicula.get('id', '-')
    tarifa = pelicula.get('tarifa', 0)

    datos = [fecha, sala_id, titulo, pelicula.get('hora'), asiento, nombre, cedula, "VENTA", tarifa]
    _escribir_linea(datos)
    print(f"Venta registrada en: {ARCHIVO_VENTAS}")

def registrar_cancelacion(pelicula, asiento):
    fecha = datetime.now().strftime("%d/%m/%Y %H:%M:%S")
    titulo = pelicula.get('titulo', '-')
    sala_id = pelicula.get('id', '-')
    
    datos = [fecha, sala_id, titulo, "-", asiento, "LIBERADO", "-", "CANCELACION", 0.0]
    _escribir_linea(datos)


def eliminar_venta(pelicula, asiento_target):
    if not os.path.exists(ARCHIVO_VENTAS):
        print("Error: No existe el archivo de ventas.")
        return False

    sala_target = str(pelicula.get('id', '-'))
    
    print(f"Buscando -> Sala: {sala_target} | Asiento: {asiento_target}")

    lista_nueva = []
    encontrado = False

    try:
        with open(ARCHIVO_VENTAS, mode='r', encoding='utf-8') as f:
            reader = csv.reader(f, delimiter=';')
            
            for row in reader:
                if not row or row[0] == "Fecha":
                    lista_nueva.append(row)
                    continue
                sala_csv = row[1]
                asiento_csv = row[4] 

                
                if sala_csv == sala_target and asiento_csv == asiento_target:
                    encontrado = True
                    print(f"Eliminando venta de: {asiento_target}")
                else:
                    lista_nueva.append(row)

        if encontrado:
            with open(ARCHIVO_VENTAS, mode='w', newline='', encoding='utf-8') as f:
                writer = csv.writer(f, delimiter=';')
                writer.writerows(lista_nueva)
            return True
        else:
            print(">> No se encontró coincidencia en el archivo.")
            return False

    except Exception as e:
        print(f"Error al eliminar venta: {e}")
        return False