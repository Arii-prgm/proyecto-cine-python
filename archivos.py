import json
import os
import csv
import tkinter as tk
from tkinter import messagebox, ttk
from datetime import datetime

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
RUTA_FUNCIONES = os.path.join(BASE_DIR, "funciones.json")
SALAS_CREADAS = os.path.join(BASE_DIR, "salas_creadas")
RUTA_VENTAS = os.path.join(BASE_DIR, "historial_ventas.csv")
RUTA_RESERVAS = os.path.join(BASE_DIR, "base_datos_reservas.csv")


def cargar_funciones():
    try:
        if not os.path.exists(RUTA_FUNCIONES): return []
        with open(RUTA_FUNCIONES, "r", encoding="utf-8") as f: return json.load(f)
    except: return []

def agregar_funcion_json(nueva):
    func = cargar_funciones()
    func.append(nueva)
    try:
        with open(RUTA_FUNCIONES, "w", encoding="utf-8") as f: json.dump(func, f, indent=4)
        return True
    except: return False

def _ruta_unica(pelicula):
    if not os.path.exists(SALAS_CREADAS): 
        try: os.makedirs(SALAS_CREADAS)
        except: pass

    id_sala = str(pelicula.get('id', '0')).strip()
    titulo = str(pelicula.get('titulo', 'X')).strip().replace(" ", "_").replace(":", "")
    hora = str(pelicula.get('hora', '0000')).strip().replace(":", "")
    fecha_hoy = datetime.now().strftime("%Y%m%d")

    nombre = f"sala_{id_sala}_{titulo}_{hora}_{fecha_hoy}.txt"
    return os.path.join(SALAS_CREADAS, nombre)

def cargar_matriz_sala(pelicula, filas, columnas):
    ruta = _ruta_unica(pelicula)
    matriz = []
    try:
        with open(ruta, "r", encoding="utf-8") as f:
            for l in f: matriz.append(l.strip().split(","))
        if len(matriz) == filas: return matriz
    except: pass
    return [["[L]" for _ in range(columnas)] for _ in range(filas)]

def guardar_matriz_sala(pelicula, matriz):
    ruta = _ruta_unica(pelicula)
    try:
        with open(ruta, "w", encoding="utf-8") as f:
            for fila in matriz: f.write(",".join(fila) + "\n")
    except: pass

def reiniciar_sala_txt(pelicula):
    ruta = _ruta_unica(pelicula)
    if os.path.exists(ruta):
        try: os.remove(ruta); return True
        except: return False
    return True

def mostrar_reporte_csv():
    selector = tk.Toplevel()
    selector.title("Reportes")
    selector.geometry("300x150")
    seleccion = [None] 

    def set_diario(): seleccion[0] = "DIARIO"; selector.destroy()
    def set_historico(): seleccion[0] = "HISTORICO"; selector.destroy()

    tk.Label(selector, text="Seleccione Reporte", font=("Arial", 11, "bold")).pack(pady=15)
    tk.Button(selector, text="Ventas de HOY", command=set_diario, bg="#AED6F1", width=20).pack(pady=5)
    tk.Button(selector, text="Historial General", command=set_historico, bg="#D7BDE2", width=20).pack(pady=5)
    selector.wait_window()
    
    if seleccion[0] is None: return

    es_diario = (seleccion[0] == "DIARIO")
    hoy_str = datetime.now().strftime("%d/%m/%Y")

    ventana = tk.Toplevel()
    ventana.title(f"Reporte - {seleccion[0]}")
    ventana.geometry("1100x600")
    
    cols = ("Fecha", "Sala", "Pelicula", "Hora", "Asiento", "Cliente", "Cedula", "Tipo", "Monto")
    tree = ttk.Treeview(ventana, columns=cols, show="headings")
    
    for c in cols:
        tree.heading(c, text=c)
        tree.column(c, width=90, anchor="center")
    tree.column("Pelicula", width=180)
    
    sc = ttk.Scrollbar(ventana, orient="vertical", command=tree.yview)
    tree.configure(yscrollcommand=sc.set)
    sc.pack(side="right", fill="y")
    tree.pack(fill="both", expand=True, padx=10, pady=10)

    total_ventas = 0.0

    if os.path.exists(RUTA_VENTAS):
        try:
            with open(RUTA_VENTAS, mode="r", encoding="utf-8") as f:
                reader = csv.reader(f, delimiter=";")
                for row in reader:
                    if not row: continue
                    if row[0] == "Fecha": continue 

                    raw_fecha = row[0]
                    parte_fecha = raw_fecha.split(" ")[0]

                    fecha_display = raw_fecha
                    if "-" in parte_fecha:
                        try:
                            anio, mes, dia = parte_fecha.split("-")
                            fecha_display_corta = f"{dia}/{mes}/{anio}"
                        except:
                            fecha_display_corta = parte_fecha
                    else:
                        fecha_display_corta = parte_fecha

                    if es_diario and fecha_display_corta != hoy_str: 
                        continue

                    valores_fila = list(row)
                    valores_fila[0] = fecha_display_corta 
                    tree.insert("", "end", values=valores_fila)

                    try:
                        if "VENTA" in row:
                            monto_str = row[-1] 
                            total_ventas += float(monto_str)
                    except: pass

        except Exception as e:
            print(f"Error leyendo ventas: {e}")

    if os.path.exists(RUTA_RESERVAS):
        print(f"\n--- DEPURACIÓN RESERVAS (Hoy: {hoy_str}) ---")
        try:
            with open(RUTA_RESERVAS, mode="r", encoding="utf-8") as f:
                reader = csv.reader(f, delimiter=";")
                for row in reader:
                    if not row or row[0] in ["ID_UNICO", "ID"]: continue
                    if len(row) < 7: continue

                    raw_fecha = row[7].strip() if len(row) > 7 else ""

                    if raw_fecha == "":
                        fecha_final = hoy_str 
                        print(f"Aviso: Reserva de {row[5]} sin fecha. Asumiendo HOY.")
                    else:
                        try:
                            solo_fecha = raw_fecha.split(" ")[0]

                            if "-" in solo_fecha:
                                parts = solo_fecha.split("-")
                                if len(parts) == 3: 
                                    fecha_final = f"{parts[2]}/{parts[1]}/{parts[0]}"
                                else:
                                    fecha_final = solo_fecha

                            elif "/" in solo_fecha:
                                parts = solo_fecha.split("/")
                                if len(parts) == 3:
                                    d, m, y = parts
                                    if len(y) == 2: y = "20" + y
                                    fecha_final = f"{d.zfill(2)}/{m.zfill(2)}/{y}"
                                else:
                                    fecha_final = solo_fecha
                            else:
                                fecha_final = solo_fecha 

                        except Exception as e:
                            print(f"Error procesando fecha '{raw_fecha}': {e}")
                            fecha_final = raw_fecha

                   
                    if es_diario:
                        
                        if fecha_final != hoy_str:
                            
                            continue
                        
                    valores = [
                        fecha_final,  # Fecha
                        row[1],       # Sala
                        row[3],       # Pelicula
                        row[4],       # Hora
                        row[2],       # Asiento
                        row[5],       # Cliente
                        row[6],       # Cedula
                        "RESERVA", 
                        "$0.00"
                    ]
                    tree.insert("", "end", values=valores, tags=('res',))

        except Exception as e:
            print(f"Error en reporte: {e}")

    tree.tag_configure('res', foreground='orange')
    tk.Label(ventana, text=f"Total de Ventas: ${total_ventas:.2f}", font=("Arial", 14, "bold"), fg="green").pack(pady=10)