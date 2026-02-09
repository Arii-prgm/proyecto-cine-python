import csv
import os
import archivos
import reservas
import ventas
import datetime

RUTA_PROYECTO = os.path.dirname(os.path.abspath(__file__))
RUTA_USUARIOS = os.path.join(RUTA_PROYECTO, 'usuarios.csv')
RUTA_CLIENTES_DB = os.path.join(RUTA_PROYECTO, 'clientes_registrados.csv')
RUTA_EMPLEADOS_DB = os.path.join(RUTA_PROYECTO, 'empleados.csv')
RUTA_FECHA = os.path.join(RUTA_PROYECTO, 'ultima_fecha_reinicio.txt')

filas = 10
columnas = 10
letra_fila = ['A','B','C','D','E','F','G','H','I','J']
sala = []
pelicula_actual = {}
accion_actual = "Sin selección"
vista_usuario = "" 

datos_sesion_activa = None 


def verificar_cambio_dia():
    fecha_hoy = datetime.date.today().strftime("%Y-%m-%d")
    ultima_fecha_registrada = ""

    if os.path.exists(RUTA_FECHA):
        try:
            with open(RUTA_FECHA, 'r') as archivo_fecha:
                ultima_fecha_registrada = archivo_fecha.read().strip()
        except:
            ultima_fecha_registrada = ""

    if ultima_fecha_registrada != fecha_hoy:
        print("Iniciando limpieza general de todas las salas...")

        funciones_programadas = archivos.cargar_funciones() 

        if funciones_programadas:
            for funcion in funciones_programadas:
                titulo = funcion.get('titulo', 'Desconocido')
                print(f" > Reiniciando sala para: {titulo}")

                if hasattr(archivos, 'reiniciar_sala_txt'):
                    archivos.reiniciar_sala_txt(funcion)
        else:
            print("No se encontraron funciones para reiniciar.")

        with open(RUTA_FECHA, 'w') as archivo_fecha:
            archivo_fecha.write(fecha_hoy)
            
       
        return True
    
    return False


def inicializar_sala():
    global sala
    verificar_cambio_dia() 
    sala = archivos.cargar_matriz_sala(pelicula_actual, filas, columnas)


def _usuario_ya_existe(usuario_nuevo):
    if not os.path.exists(RUTA_USUARIOS): 
        return False
    
    usuario_limpio = usuario_nuevo.strip().upper()

    try:
        with open(RUTA_USUARIOS, mode='r', encoding='utf-8-sig') as f:
            for linea in f:
                linea = linea.strip()
                if not linea: continue
 
                partes = linea.split(';')

                if len(partes) == 1:
                    partes = linea.split(',')

                if len(partes) > 0:
                    usuario_csv = partes[0].strip().upper()
                    if usuario_csv == usuario_limpio:
                        return True
    except: 
        return False
        
    return False


def _cedula_existe_en_sistema(cedula_target):
    cedula_target = cedula_target.strip()

    todas_las_filas = []
    
   
    if os.path.exists(RUTA_CLIENTES_DB):
        try:
            with open(RUTA_CLIENTES_DB, mode='r', encoding='utf-8') as f:
                reader = csv.reader(f, delimiter=';')
                todas_las_filas.extend(list(reader))
        except: pass

   
    if os.path.exists(RUTA_EMPLEADOS_DB):
        try:
            with open(RUTA_EMPLEADOS_DB, mode='r', encoding='utf-8') as f:
                reader = csv.reader(f, delimiter=';')
                todas_las_filas.extend(list(reader))
        except: pass

    def verificar_recursivo(lista, indice):
        if indice >= len(lista):
            return False
        fila = lista[indice]
        if len(fila) > 0 and fila[0] == cedula_target:
            return True

        return verificar_recursivo(lista, indice + 1)
    return verificar_recursivo(todas_las_filas, 0)


def _buscar_datos_cliente_por_usuario(usuario_target):
    if not os.path.exists(RUTA_CLIENTES_DB): return None
    try:
        with open(RUTA_CLIENTES_DB, mode='r', encoding='utf-8') as f:
            reader = csv.reader(f, delimiter=';')
            for row in reader:
                if len(row) >= 4:
                    if row[3].strip().upper() == usuario_target.strip().upper():
                        return {"nombre": row[1], "cedula": row[0]}
    except: pass
    return None

def validar_login(usuario_ingresado, password_ingresado):
    if not os.path.exists(RUTA_USUARIOS): return None
    try:
        with open(RUTA_USUARIOS , mode='r', encoding='utf-8-sig') as f:
            reader = csv.reader(f, delimiter=';')
            for row in reader:
                if len(row) >= 3:
                    u_csv = row[0].strip()
                    p_csv = row[1].strip()
                    rol_csv = row[2].strip().upper()
                    
                    if u_csv == usuario_ingresado and p_csv == password_ingresado:
                        global vista_usuario, datos_sesion_activa
                        vista_usuario = rol_csv

                        datos_personales = None

                        if rol_csv == "CLIENTE":
                            datos_personales = _buscar_datos_cliente_por_usuario(u_csv)
                        
                        if datos_personales:
                            datos_sesion_activa = datos_personales
                        else:
                            datos_sesion_activa = None
                        return rol_csv
        return None
    except Exception as e:
        print(f"Error login: {e}")
        return None


def registrar_cliente_completo(nombre, cedula, correo, usuario, password):
    if not nombre or not cedula or not correo or not usuario or not password:
        return False, "Todos los campos son obligatorios."
    
    if _usuario_ya_existe(usuario):
        return False, f"El usuario '{usuario}' ya está en uso. Elige otro."
    
    if len(cedula) != 10 or not cedula.isdigit():
        return False, "La cédula debe tener exactamente 10 números."
    
    if _cedula_existe_en_sistema(cedula):
        return False, "Error: Esa cédula ya está registrada en el sistema."

    try:
        with open(RUTA_USUARIOS, mode='a', newline='', encoding='utf-8') as f:
            writer = csv.writer(f, delimiter=';')
            writer.writerow([usuario, password, "CLIENTE"])

        archivo_existe = os.path.exists(RUTA_CLIENTES_DB)
        with open(RUTA_CLIENTES_DB, mode='a', newline='', encoding='utf-8') as f:
            writer = csv.writer(f, delimiter=';')
            if not archivo_existe: writer.writerow(["CEDULA", "NOMBRE", "CORREO", "USUARIO"])
            writer.writerow([cedula, nombre, correo, usuario])

        return True, "Cuenta creada exitosamente."
    except Exception as e:
        return False, f"Error al guardar: {e}"


def crear_usuario_empleado(nombre, cedula, usuario, password):
    if not nombre or not cedula or not usuario or not password:
        return False, "Todos los campos son obligatorios."
    if len(cedula) != 10 or not cedula.isdigit():
        return False, "La cédula debe tener exactamente 10 números."
    
    if _usuario_ya_existe(usuario):
        return False, f"El usuario '{usuario}' ya está en uso. Elige otro."
    
    if _cedula_existe_en_sistema(cedula):
        return False, "Error: Esa cédula ya pertenece a otra persona."

    if os.path.exists(RUTA_USUARIOS):
        with open(RUTA_USUARIOS, 'r', encoding='utf-8') as f:
            for linea in f:
                datos = linea.strip().split(';')
                if len(datos) >= 1 and datos[0] == usuario:
                    return False, f"Error: El usuario '{usuario}' ya existe."

    try:
        with open(RUTA_USUARIOS, mode='a', newline='', encoding='utf-8') as f:
            writer = csv.writer(f, delimiter=';')
            writer.writerow([usuario, password, "EMPLEADO"])

        archivo_existe = os.path.exists(RUTA_EMPLEADOS_DB)
        with open(RUTA_EMPLEADOS_DB, mode='a', newline='', encoding='utf-8') as f:
            writer = csv.writer(f, delimiter=';')
            if not archivo_existe: writer.writerow(["CEDULA", "NOMBRE", "USUARIO"])
            writer.writerow([cedula, nombre, usuario])

        return True, f"Empleado {nombre} registrado con éxito."
    except Exception as e:
        return False, f"Error al guardar: {e}"


def crear_nueva_pelicula(titulo, hora, sala_id, tarifa):
    if not titulo or not hora: return False, "Faltan datos"
    lista_existente = archivos.cargar_funciones()
    for p in lista_existente:
        if (p['titulo'] == titulo.upper() and 
            p['hora'] == hora and 
            p['id'] == sala_id):
            return False, "¡Esa función ya existe!"
    nueva = {"titulo": titulo.upper(), "hora": hora, "id": sala_id, "tarifa": tarifa}
    if hasattr(archivos, 'agregar_funcion_json'):
        archivos.agregar_funcion_json(nueva); 
        return True, "Pelicula registrada"
    return False, "Error archivos"

def obtener_lista_funciones(): 
    return archivos.cargar_funciones()
def validar_datos_cliente(n, c): 
    return (True, "") if n and c else (False, "Datos faltantes")
def obtener_info_asiento(f, c): 
    return sala[f][c], f"{letra_fila[f]}-{c+1}"


def confirmar_venta(f, c, u, n, ced): 
    estado_anterior = sala[f][c]

    if estado_anterior == "[R]":
        if hasattr(reservas, 'eliminar_reserva'):
            reservas.eliminar_reserva(pelicula_actual, u)
    sala[f][c] = "[V]"
    ventas.registrar_venta(pelicula_actual, u, n, ced)
    archivos.guardar_matriz_sala(pelicula_actual, sala)

def confirmar_reserva(f, c, u, n, ced): 
    sala[f][c] = "[R]"
    reservas.registrar_reserva(pelicula_actual, u, n, ced)
    archivos.guardar_matriz_sala(pelicula_actual, sala)

def confirmar_liberacion(f, c, u): 
    
    estado_anterior = sala[f][c]

    
    sala[f][c] = "[L]"
    archivos.guardar_matriz_sala(pelicula_actual, sala)

    
    print(f"Liberando asiento {u}. Estado anterior detectado: {estado_anterior}")

    if estado_anterior == "[R]":
        
        print(f"Eliminando de RESERVAS...")
        if hasattr(reservas, 'eliminar_reserva'):
            reservas.eliminar_reserva(pelicula_actual, u)

    elif estado_anterior == "[V]":
       
        print(f"Eliminando de VENTAS...")
        if hasattr(ventas, 'eliminar_venta'):
            ventas.eliminar_venta(pelicula_actual, u)

def reiniciar_sala_completa():
    if archivos.reiniciar_sala_txt(pelicula_actual):
        inicializar_sala(); return True
    return False


datos_sesion_activa = None


def validar_login(usuario_ingresado, password_ingresado):
    if not os.path.exists(RUTA_USUARIOS): return None
    
    try:
        with open(RUTA_USUARIOS, mode='r', encoding='utf-8-sig') as f:
            reader = csv.reader(f, delimiter=';')
            for row in reader:
               
                if len(row) >= 3:
                    u_csv = row[0].strip()
                    p_csv = row[1].strip()
                    rol_csv = row[2].strip().upper()
                    
                    if u_csv == usuario_ingresado and p_csv == password_ingresado:
                        global vista_usuario, datos_sesion_activa
                        vista_usuario = rol_csv
                        
                        datos_personales = None

                        if rol_csv == "CLIENTE":
                            datos_personales = _buscar_datos_cliente_por_usuario(u_csv)

                        if datos_personales:
                            datos_sesion_activa = datos_personales
                            print(f"Sesión Guardada para: {datos_sesion_activa['nombre']}")
                        else:
                            datos_sesion_activa = None
                        
                        return rol_csv
        return None
    except Exception as e:
        print(f"Error login: {e}")
        return None

def obtener_datos_sesion():
    return datos_sesion_activa