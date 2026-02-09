import csv
import os
from tkinter import messagebox, simpledialog
import datetime


RUTA_PROYECTO = os.path.dirname(os.path.abspath(__file__))
RUTA_RESERVAS = os.path.join(RUTA_PROYECTO, "base_datos_reservas.csv")
RUTA_VENTAS = os.path.join(RUTA_PROYECTO, "historial_ventas.csv")

def _cargar_todas_las_reservas():
    reservas = {}
    if not os.path.exists(RUTA_RESERVAS):
        return reservas

    try:
        with open(RUTA_RESERVAS, mode='r', encoding='utf-8') as archivo:
            lector_csv = csv.reader(archivo, delimiter=';')
            for row in lector_csv:
                
                if not row or row[0] == "ID_UNICO" or row[0] == "ID":
                    continue
                
                
                id_unico = row[0]
                
                
                fecha_guardada = "S/F"
                if len(row) > 7:
                    fecha_guardada = row[7]

                reservas[id_unico] = {
                    "sala": row[1],
                    "asiento": row[2],
                    "pelicula": row[3],
                    "hora": row[4],
                    "cliente": row[5],
                    "cedula": row[6],
                    "fecha": fecha_guardada  
                }
    except Exception as e:
        print(f"Error cargando reservas: {e}")
        
    return reservas
def _guardar_todas_las_reservas(reservas):
    try:
        with open(RUTA_RESERVAS, mode='w', newline='', encoding='utf-8') as archivo:
            escritor_csv = csv.writer(archivo, delimiter=';')
            escritor_csv.writerow(["ID_UNICO", "SALA", "ASIENTO", "PELICULA", "HORA", "CLIENTE", "CEDULA", "FECHA"])
            for id_unico, reserva in reservas.items():
                
                escritor_csv.writerow([
                    id_unico,
                    reserva['sala'],
                    reserva['asiento'],
                    reserva['pelicula'],
                    reserva['hora'],
                    reserva['cliente'],
                    reserva['cedula'],
                    reserva.get('fecha', '')
                ])
                
        print(f"Reserva guardada en {RUTA_RESERVAS}")
        return True
        
    except PermissionError:
        messagebox.showerror("Error Crítico", "No se puede guardar la reserva.\n\nCIERRE EL ARCHIVO EXCEL 'base_datos_reservas.csv' e intente de nuevo.")
        return False
    
    except Exception as error:
        print(f"Error al guardar reservas: {error}")
        return False


def registrar_reserva(pelicula, asiento, nombre_cliente, cedula_cliente):
    id_sala = pelicula.get('id', '0')
    id_reserva = f"{id_sala}_{asiento}"
    fecha_actual = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    print(f"Registrando reserva {id_reserva} para {nombre_cliente}")

    reservas = _cargar_todas_las_reservas()
 
    reservas[id_reserva] = {
        "sala": str(id_sala),
        "asiento": asiento,
        "pelicula": pelicula.get('titulo', 'No especificado'),
        "hora": pelicula.get('hora', '00:00'),
        "cliente": nombre_cliente, 
        "cedula": cedula_cliente,
        "fecha": fecha_actual      
    }
    _guardar_todas_las_reservas(reservas)

def obtener_cedula_reserva(pelicula, asiento):
    id_sala = pelicula.get('id', '0')
    id_reserva = f"{id_sala}_{asiento}"
    reservas = _cargar_todas_las_reservas()
    
    if id_reserva in reservas:
        return reservas[id_reserva].get('cedula')
    
    return None


def _buscar_reservas_recursivo(reservas_lista, indice_actual, cedula_buscada, resultados, nombre_encontrado_ref):
    if indice_actual >= len(reservas_lista):
        return resultados

    id_reserva, datos = reservas_lista[indice_actual]

    if datos.get("cedula") == cedula_buscada:

        if nombre_encontrado_ref[0] is None:
            nombre_encontrado_ref[0] = datos['cliente']

        raw_fecha = datos.get('fecha', 'S/F')
        fecha_linda = raw_fecha
        try:
            if " " in raw_fecha: fecha_linda = raw_fecha.split(" ")[0]
        except: pass

        texto_formateado = (f"📅 Fecha: {fecha_linda} | 🎬 {datos['pelicula']} | "
                            f"🚪 Sala {datos['sala']} - Asiento {datos['asiento']}")
        
        resultados.append(texto_formateado)

    return _buscar_reservas_recursivo(reservas_lista, indice_actual + 1, cedula_buscada, resultados, nombre_encontrado_ref)


def buscar_reserva():
    cedula_cliente = simpledialog.askstring("Buscar Reserva", "Ingrese Cédula del Cliente:")
    if not cedula_cliente: return

    reservas_encontradas = _cargar_todas_las_reservas()
    lista_reservas = list(reservas_encontradas.items())

    nombre_ref = [None] 

    resultados = _buscar_reservas_recursivo(lista_reservas, 0, cedula_cliente.strip(), [], nombre_ref)

    if resultados:
        nombre_del_cliente = nombre_ref[0] if nombre_ref[0] else "Desconocido"
    
        
        mensaje = f"CLIENTE: {nombre_del_cliente}\nCédula: {cedula_cliente}\n\n" + "\n".join(resultados)
        
        messagebox.showinfo("Reservas Encontradas", mensaje)
    else:
        messagebox.showwarning("Sin resultados", "No se encontraron reservas para esa cédula.")


def buscar_reserva():
    cedula_cliente = simpledialog.askstring("Buscar Reserva", "Ingrese Cédula del Cliente:")
    if not cedula_cliente: return

    reservas_encontradas = _cargar_todas_las_reservas()
    lista_reservas = list(reservas_encontradas.items())

    nombre_ref = [None] 

    resultados = _buscar_reservas_recursivo(lista_reservas, 0, cedula_cliente.strip(), [], nombre_ref)

    if resultados:
        nombre_del_cliente = nombre_ref[0] if nombre_ref[0] else "Desconocido"
 
        mensaje = f"CLIENTE: {nombre_del_cliente}\nCédula: {cedula_cliente}\n\n" + "\n".join(resultados)
        
        messagebox.showinfo("Reservas Encontradas", mensaje)
    else:
        messagebox.showwarning("Sin resultados", "No se encontraron reservas para esa cédula.")


def _eliminar_reserva_recursivo(lista_claves, indice_actual, clave_buscada, reservas):
    if indice_actual >= len(lista_claves):
        return False

    if lista_claves[indice_actual] == clave_buscada:
        del reservas[clave_buscada]
        return True

    return _eliminar_reserva_recursivo(lista_claves, indice_actual + 1, clave_buscada, reservas)



def _eliminar_de_historial(titulo_pelicula, asiento_objetivo):

    if not os.path.exists(RUTA_VENTAS):
        return

    lineas_finales = []
    
    try:
        with open(RUTA_VENTAS, "r", encoding="utf-8") as f:
            lector = csv.reader(f, delimiter=';')
            
            for fila in lector:
                if not fila or len(fila) < 5: 
                    lineas_finales.append(fila)
                    continue

            
                peli_csv = fila[3]
                asiento_csv = fila[5]

                
                if peli_csv == titulo_pelicula and asiento_csv == asiento_objetivo:
                    continue 
                
              
                lineas_finales.append(fila)

        with open(RUTA_VENTAS, "w", newline='', encoding="utf-8") as f:
            escritor = csv.writer(f, delimiter=';')
            escritor.writerows(lineas_finales)
            
    except Exception as e:
        print(f"Advertencia: No se pudo limpiar el historial: {e}")


def eliminar_reserva(pelicula, asiento):
    id_sala = pelicula.get('id', '0')
    clave_reserva = f"{id_sala}_{asiento}"

    reservas = _cargar_todas_las_reservas()
    lista_claves = list(reservas.keys())

    fue_eliminada = _eliminar_reserva_recursivo(lista_claves, 0, clave_reserva, reservas)

    if fue_eliminada:
        _guardar_todas_las_reservas(reservas)
        return True

    return False