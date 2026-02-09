import tkinter as tk
from tkinter import messagebox, simpledialog
import logica   
import reservas 
import archivos 
import sonidos  


COLOR_FONDO = "#121212"        
COLOR_PANEL = "#1E1E1E"        
COLOR_INPUT = "#333333"        
COLOR_BOTON = "#333333"        
COLOR_TEXTO = "#E0E0E0"        
COLOR_ACENTO = "#E50914"       
COLOR_HOVER = "#B20710"        
COLOR_LIBERADO = "#2E7D32"     
COLOR_VENDIDO = "#B71C1C"      
COLOR_RESERVADO = "#FFD600"    
COLOR_TEXTO_BTN = "#FFFFFF"

FONT_TITLE = ("Helvetica", 22, "bold")
FONT_SUBTITLE = ("Helvetica", 14, "bold")
FONT_NORMAL = ("Helvetica", 11)
FONT_BOLD = ("Helvetica", 11, "bold")

principal = None
contenedor_asientos = None
lbl_accion_configuracion = None
lbl_contador_configuracion = None

def estilo_entry_moderno(widget):   
    widget.config(bg=COLOR_INPUT, fg="white", insertbackground="white", relief="flat", font=("Arial", 11))

def estilo_boton_menu(widget):    
    widget.config(bg=COLOR_PANEL, fg="white", activebackground=COLOR_BOTON, activeforeground="white", relief="flat", font=("Arial", 10), anchor="w", padx=20)

def inicializar_sala():
    logica.inicializar_sala()

def registrar_datos_cliente(titulo):
    ventana = tk.Toplevel()
    ventana.title(titulo)
    ventana.geometry("350x280")
    ventana.resizable(False, False)
    ventana.configure(bg=COLOR_PANEL)
    ventana.grab_set()

    resultado = {"nombre": None, "cedula": None}

    tk.Label(ventana, text="Nombre completo", bg=COLOR_PANEL, fg=COLOR_TEXTO, font=FONT_BOLD).pack(pady=(20, 5))
    entry_nombre = tk.Entry(ventana, width=30); estilo_entry_moderno(entry_nombre)
    entry_nombre.pack(pady=5, ipady=3)
    
    tk.Label(ventana, text="Número de cédula", bg=COLOR_PANEL, fg=COLOR_TEXTO, font=FONT_BOLD).pack(pady=(10, 5))
    entry_cedula = tk.Entry(ventana, width=30); estilo_entry_moderno(entry_cedula)
    entry_cedula.pack(pady=5, ipady=3)

    def registrar():
        nombre = entry_nombre.get().strip()
        numero_cedula = entry_cedula.get().strip()
        es_valido, mensaje = logica.validar_datos_cliente(nombre, numero_cedula)
        
        if not es_valido:
            messagebox.showerror("Error", mensaje)
            return
        
        if len(nombre) > 50:
            messagebox.showerror("Error", "Nombre muy largo.")
            return
        if not numero_cedula.isdigit() or len(numero_cedula) != 10:
            messagebox.showerror("Error", "Cédula inválida (10 dígitos).")
            return
        if ";" in nombre:
            messagebox.showerror("Error", "Caracteres prohibidos (;).")
            return

        resultado["nombre"] = nombre
        resultado["cedula"] = numero_cedula
        ventana.destroy()

    def cancelar():
        ventana.destroy()

    frame_botones = tk.Frame(ventana, bg=COLOR_PANEL)
    frame_botones.pack(pady=25)
    
    tk.Button(frame_botones, text="Confirmar", bg=COLOR_ACENTO, fg="white", font=FONT_BOLD, width=12, relief="flat", command=registrar).pack(side="left", padx=10)
    tk.Button(frame_botones, text="Cancelar", bg="#555", fg="white", font=FONT_BOLD, width=12, relief="flat", command=cancelar).pack(side="left", padx=10)

    ventana.wait_window()

    if resultado["nombre"] and resultado["cedula"]:
        return resultado["nombre"], resultado["cedula"]
    else:
        return None

def clic_en_asiento(fila_numero, columna_numero):
    estado_asiento = logica.sala[fila_numero][columna_numero]
    ubicacion_asiento = f"{logica.letra_fila[fila_numero]}-{columna_numero + 1}"

    titulo = logica.pelicula_actual.get('titulo', 'No definido')
    hora = logica.pelicula_actual.get('hora', ' : ')
    tarifa = logica.pelicula_actual.get('tarifa', 0.0)
    id_sala = logica.pelicula_actual.get('id', '-')

    total = tarifa 

    if estado_asiento == "[R]" and logica.vista_usuario in ["EMPLEADO", "ADMIN"]:
        
        ventana_opciones = tk.Toplevel()
        ventana_opciones.title(f"Gestionar {ubicacion_asiento}")
        ventana_opciones.geometry("350x220")
        ventana_opciones.resizable(False, False)
        ventana_opciones.configure(bg=COLOR_PANEL)
        ventana_opciones.grab_set()

        tk.Label(ventana_opciones, text=f"ASIENTO RESERVADO", fg="orange", bg=COLOR_PANEL, font=("Helvetica", 14, "bold")).pack(pady=(15, 5))
        tk.Label(ventana_opciones, text=f"Ubicación: {ubicacion_asiento}", fg="white", bg=COLOR_PANEL, font=("Arial", 10)).pack(pady=(0, 15))

        def opcion_validar_y_cobrar():
            ventana_opciones.destroy()
            cedula_real = reservas.obtener_cedula_reserva(logica.pelicula_actual, ubicacion_asiento)
            cedula_ingresada = simpledialog.askstring("Validación de Identidad",
                                    f"ASIENTO RESERVADO: {ubicacion_asiento}\n\n"
                                    f"Solicite la cedula al cliente.\n"
                                    f"Ingrese el número de Cédula para liberar la venta:") 
                                    
            if cedula_ingresada:
                if cedula_ingresada.strip() == cedula_real:
                    nombre_cliente = "Muchas gracias por su compra (Reserva Validada)" 
                    
                    if messagebox.askyesno("Cobrar Entrada", f"Identidad Correcta.\n\nTotal a pagar: ${total}\n¿Procesar pago?"):
                        logica.confirmar_venta(fila_numero, columna_numero, ubicacion_asiento, nombre_cliente, cedula_real)
                        
                        try: sonidos.venta(); 
                        except: pass
                        dibujar_sala()

                        recibo = (f"=== RECIBO DE PAGO DE RESERVA ===\n\n"
                                  f"Película: {titulo}\nAsiento: {ubicacion_asiento}\n"
                                  f"Cliente: {cedula_real}\nTotal Pagado: ${total}")
                        messagebox.showinfo("Venta Exitosa", recibo)
                else:
                    messagebox.showerror("Error de Identidad", f"La cédula ingresada ({cedula_ingresada}) NO coincide con la reserva.")
                    
        def opcion_liberar():
            ventana_opciones.destroy()
            if messagebox.askyesno("Liberar Asiento", f"¿Está seguro de eliminar la reserva del asiento {ubicacion_asiento}?\nQuedará libre para la venta."):
                logica.confirmar_liberacion(fila_numero, columna_numero, ubicacion_asiento)
                try: sonidos.cancelar(); 
                except: pass
                dibujar_sala()
                messagebox.showinfo("Listo", "El asiento ha sido liberado.")

        
        tk.Button(ventana_opciones, text="Validar Dueño", command=opcion_validar_y_cobrar, 
                  bg="#2E7D32", fg="white", font=("Arial", 11, "bold"), width=25, pady=5, relief="flat").pack(pady=5)
        
        tk.Button(ventana_opciones, text="🗑 Liberar / Eliminar", command=opcion_liberar, 
                  bg="#C62828", fg="white", font=("Arial", 11, "bold"), width=25, pady=5, relief="flat").pack(pady=5)

        return 


    if logica.accion_actual == "Vender entrada.":
        if estado_asiento == "[L]":
            datos_registro = registrar_datos_cliente(f"COMPRA ({ubicacion_asiento})")
            if not datos_registro: return 
            nombre_completo, numero_cedula = datos_registro

            msg_confirm = f"Confirmar Venta:\n\nPelícula: {titulo}\nAsiento: {ubicacion_asiento}\nPrecio: ${total}\n\n¿Procesar?"
            if messagebox.askokcancel("Confirmar", msg_confirm):
                logica.confirmar_venta(fila_numero, columna_numero, ubicacion_asiento, nombre_completo, numero_cedula)
                try: sonidos.venta(); 
                except: pass
                dibujar_sala()
                messagebox.showinfo("Venta", "Venta registrada con éxito.")

        elif estado_asiento == "[V]":
            messagebox.showwarning("Ocupado", "Este asiento ya está vendido.")
            
        elif estado_asiento == "[R]" and logica.vista_usuario == "CLIENTE":
             messagebox.showinfo("Reservado", "Este asiento está reservado. Acérquese a taquilla para pagar.")

    elif logica.accion_actual == "Reservar asiento.":
        if estado_asiento == "[L]":
            datos_registro = registrar_datos_cliente(f"RESERVA ({ubicacion_asiento})")
            if not datos_registro: return
            nombre_completo, numero_cedula = datos_registro
            
            if messagebox.askokcancel("Confirmar Reserva", f"¿Reservar asiento {ubicacion_asiento}?"):
                logica.confirmar_reserva(fila_numero, columna_numero, ubicacion_asiento, nombre_completo, numero_cedula)
                dibujar_sala()
                messagebox.showinfo("Reservado", "Asiento reservado con éxito.")
        else:
            messagebox.showwarning("No disponible", "El asiento no está libre.")

    elif logica.accion_actual == "Cancelar/liberar.":
         if logica.vista_usuario in ["EMPLEADO", "ADMIN"]:
             if estado_asiento == "[V]":
                 if messagebox.askyesno("Anular Venta", f"¿Desea anular la venta del asiento {ubicacion_asiento}?"):
                    pass_admin = simpledialog.askstring("Seguridad", "Contraseña Admin:", show='*')
                    if pass_admin == "12345678":
                        logica.confirmar_liberacion(fila_numero, columna_numero, ubicacion_asiento)
                        dibujar_sala()
                        messagebox.showinfo("Venta anulada y asiento libre.")
                    else:
                        messagebox.showerror("Error", "Contraseña incorrecta.")

def cambiar_modo(nuevo_modo):
    logica.accion_actual = nuevo_modo
    if lbl_accion_configuracion:
        lbl_accion_configuracion.config(text=f"MODO ACTIVO: {nuevo_modo.upper()}", fg=COLOR_ACENTO)

def dibujar_sala():
    for elemento in contenedor_asientos.winfo_children():
        elemento.destroy()

    asientos_libres = 0
    total_asientos = logica.filas * logica.columnas

    frame_pantalla = tk.Frame(contenedor_asientos, bg="#444", height=20)
    frame_pantalla.grid(row=0, column=0, columnspan=logica.columnas+1, sticky="ew", pady=(0, 20))
    tk.Label(frame_pantalla, text="P A N T A L L A", bg="#333", fg="#888", font=("Arial", 8)).pack()

   
    for columna in range(logica.columnas):
        tk.Label(contenedor_asientos, text=str(columna + 1), font=FONT_BOLD, bg=COLOR_FONDO, fg="#888").grid(row=1, column=columna + 1, pady=5)

    for fila in range(logica.filas):
        tk.Label(contenedor_asientos, text=logica.letra_fila[fila], font=FONT_BOLD, bg=COLOR_FONDO, fg="#888").grid(row=fila + 2, column=0, padx=10)

        for columna in range(logica.columnas):
            estado = logica.sala[fila][columna]
            
            color_fondo_btn = COLOR_LIBERADO
            color_texto_btn = COLOR_TEXTO_BTN
            texto_btn = estado
            
            if estado == "[L]":
                asientos_libres += 1
                texto_btn = "L" 
            elif estado == "[V]":
                color_fondo_btn = COLOR_VENDIDO
                texto_btn = "X"
            elif estado == "[R]":
                color_fondo_btn = COLOR_RESERVADO
                texto_btn = "R"
                color_texto_btn = "black"

            btn = tk.Button(contenedor_asientos, 
                            text=texto_btn, 
                            bg=color_fondo_btn, 
                            fg=color_texto_btn, 
                            width=4, height=1, 
                            font=("Arial", 9, "bold"),
                            relief="flat",
                            activebackground="white",
                            cursor="hand2",
                            command=lambda f=fila, c=columna: clic_en_asiento(f, c))
            btn.grid(row=fila + 2, column=columna + 1, padx=3, pady=3)

    texto_contador = f"Asientos disponibles: {asientos_libres}/{total_asientos}"
    
    if lbl_contador_configuracion:
        if asientos_libres == 0:
            lbl_contador_configuracion.config(text="SALA LLENA - SOLD OUT", fg=COLOR_ACENTO)
        elif asientos_libres < 10:
            lbl_contador_configuracion.config(text=f"¡Últimos asientos! ({texto_contador})", fg="orange")
        else:
            lbl_contador_configuracion.config(text=texto_contador, fg=COLOR_LIBERADO)


def pantalla_funciones():
    for elemento in principal.winfo_children():
        elemento.destroy()
        
    listado_funciones = logica.obtener_lista_funciones()
    
    frame_header = tk.Frame(principal, bg=COLOR_FONDO, pady=20)
    frame_header.pack(fill="x")
    tk.Label(frame_header, text="CARTELERA DISPONIBLE", font=("Helvetica", 24, "bold"), fg=COLOR_ACENTO, bg=COLOR_FONDO).pack()
    tk.Label(frame_header, text="Seleccione su película para continuar", font=FONT_NORMAL, fg=COLOR_TEXTO, bg=COLOR_FONDO).pack()

    if not listado_funciones:
        tk.Label(principal, text="No se encontraron funciones (.json)", fg="red", bg=COLOR_FONDO).pack(pady=20)
        tk.Button(principal, text="Salir/volver", command=pantalla_inicio, bg="black", fg="white").pack(pady=20)
        return

    contenedor_funciones = tk.Frame(principal, bg=COLOR_FONDO)
    contenedor_funciones.pack(fill="both", expand=True, padx=50, pady=10)

    vista_desplazable = tk.Canvas(contenedor_funciones, bg=COLOR_FONDO, highlightthickness=0)
    barra_desplazamiento = tk.Scrollbar(contenedor_funciones, orient="vertical", command=vista_desplazable.yview)
    
    frame_botones = tk.Frame(vista_desplazable, bg=COLOR_FONDO)
    ventana_funciones = vista_desplazable.create_window((0, 0), window=frame_botones, anchor="nw")

    frame_botones.bind("<Configure>", lambda e: vista_desplazable.configure(scrollregion=vista_desplazable.bbox("all")))
    def ajustar_ancho(event):
        vista_desplazable.itemconfig(ventana_funciones, width=event.width)

    vista_desplazable.bind("<Configure>", ajustar_ancho)
    vista_desplazable.configure(yscrollcommand=barra_desplazamiento.set)

    barra_desplazamiento.pack(side="right", fill="y")
    vista_desplazable.pack(side="left", fill="both", expand=True)

    for funcion in listado_funciones:
        tarjeta = tk.Frame(frame_botones, bg=COLOR_PANEL, pady=5, padx=5)
        tarjeta.pack(pady=10, fill="x", padx=10)
        
        texto_principal = funcion['titulo']
        texto_detalle = f"Hora: {funcion.get('hora','--')} | Sala: {funcion.get('id','?')} | Tarifa: ${funcion.get('tarifa', 0)}"
        
        lbl_tit = tk.Label(tarjeta, text=texto_principal, font=("Helvetica", 14, "bold"), fg="white", bg=COLOR_PANEL)
        lbl_tit.pack(anchor="w", padx=10, pady=(5,0))
        
        lbl_det = tk.Label(tarjeta, text=texto_detalle, font=("Arial", 10), fg="#AAA", bg=COLOR_PANEL)
        lbl_det.pack(anchor="w", padx=10, pady=(0,5))
        
        btn_seleccionar = tk.Button(tarjeta, text="SELECCIONAR", bg=COLOR_ACENTO, fg="white", font=("Arial", 10, "bold"), 
                                    relief="flat", cursor="hand2", command=lambda p=funcion: ir_a_pantalla_principal(p))
        btn_seleccionar.pack(side="right", padx=10, pady=10)

    def controlar_desplazamiento_mouse(event):
        vista_desplazable.yview_scroll(int(-1 * (event.delta/120)), "units")
    
    vista_desplazable.bind_all("<MouseWheel>", controlar_desplazamiento_mouse)

    barra_inferior = tk.Frame(principal, bg=COLOR_FONDO, pady=20)
    barra_inferior.pack(fill="x")
    
    if logica.vista_usuario == "ADMIN":
        tk.Button(barra_inferior, text="⬅ Volver al Panel Admin", command=panel_administracion, bg="#333", fg="white", relief="flat", font=FONT_BOLD, width=20, height=2).pack()
    else:
        tk.Button(barra_inferior, text="⬅ Cerrar Sesión", command=pantalla_inicio, bg="#333", fg="white", relief="flat", font=FONT_BOLD, width=20, height=2).pack()

def panel_administracion():
    for elemento in principal.winfo_children(): elemento.destroy()

    
    header = tk.Frame(principal, bg="#000000", height=70) 
    header.pack(fill="x")
    
    tk.Label(header, text="PANEL ADMINISTRADOR", font=("Helvetica", 16, "bold"), bg="#000000", fg=COLOR_ACENTO).pack(side="left", padx=30, pady=15)
    
    btn_logout = tk.Button(header, text="Cerrar Sesión", bg="#333", fg="#AAA", font=("Arial", 10, "bold"), relief="flat", command=pantalla_inicio)
    btn_logout.pack(side="right", padx=30, pady=10)

    cuerpo = tk.Frame(principal, bg=COLOR_FONDO)
    cuerpo.pack(fill="both", expand=True, padx=40, pady=40)

    col_menu = tk.Frame(cuerpo, bg=COLOR_PANEL, width=280)
    col_menu.pack(side="left", fill="y", padx=(0, 20))
    col_menu.pack_propagate(False)

    tk.Label(col_menu, text="GESTIÓN", fg="#555", bg=COLOR_PANEL, font=("Helvetica", 10, "bold")).pack(pady=(25, 15), anchor="w", padx=20)

    def btn_admin_menu(txt, cmd, color_barra):
        f = tk.Frame(col_menu, bg=COLOR_PANEL)
        f.pack(fill="x", pady=2)
        tk.Frame(f, bg=color_barra, width=5, height=40).pack(side="left")
        b = tk.Button(f, text=txt, command=cmd, bg=COLOR_PANEL, fg="white", activebackground="#333", activeforeground="white", 
                      relief="flat", anchor="w", font=("Arial", 11), padx=15, height=2)
        b.pack(side="left", fill="x", expand=True)

    btn_admin_menu("Ver Cartelera / Vender", pantalla_funciones, "#2196F3")
    btn_admin_menu("Reporte de Ventas", archivos.mostrar_reporte_csv, "#4CAF50")
    btn_admin_menu("Registrar Empleado", ventana_registro_empleado, "#FFC107")

    col_form = tk.Frame(cuerpo, bg=COLOR_FONDO)
    col_form.pack(side="right", fill="both", expand=True)

    card = tk.Frame(col_form, bg=COLOR_PANEL, padx=40, pady=40)
    card.pack(fill="both", expand=True)

    tk.Label(card, text="Ingresar Nueva Pelicula", font=("Helvetica", 20, "bold"), bg=COLOR_PANEL, fg="white").pack(anchor="w", pady=(0, 5))
    tk.Label(card, text="Complete los datos para agregar una película al sistema.", font=("Arial", 11), bg=COLOR_PANEL, fg="#888").pack(anchor="w", pady=(0, 30))

    
    frm_grid = tk.Frame(card, bg=COLOR_PANEL)
    frm_grid.pack(anchor="w", fill="x")

    def create_input(parent, label, r, c):
        tk.Label(parent, text=label, bg=COLOR_PANEL, fg="#AAA", font=("Arial", 9, "bold")).grid(row=r, column=c, sticky="w", pady=(0, 5))
        e = tk.Entry(parent, width=35); estilo_entry_moderno(e)
        e.grid(row=r+1, column=c, sticky="w", pady=(0, 25), padx=(0, 30), ipady=5)
        return e

    e_titulo = create_input(frm_grid, "TÍTULO DE LA PELÍCULA", 0, 0)
    e_hora   = create_input(frm_grid, "HORARIO (Ej: 18:00)", 2, 0)
    e_sala   = create_input(frm_grid, "NÚMERO DE SALA (ID)", 0, 1)
    e_tarifa = create_input(frm_grid, "PRECIO / TARIFA ($)", 2, 1)

    def guardar():
        res, msg = logica.crear_nueva_pelicula(e_titulo.get(), e_hora.get(), e_sala.get(), e_tarifa.get())
        if res: 
            messagebox.showinfo("Pelicula Registrada.", msg)
            e_titulo.delete(0, 'end'); e_hora.delete(0, 'end'); e_tarifa.delete(0, 'end')
        else: messagebox.showerror("Error", msg)

    btn_save = tk.Button(card, text="GUARDAR PELÍCULA", bg=COLOR_ACENTO, fg="white", font=("Arial", 11, "bold"), 
                         relief="flat", width=25, height=2, cursor="hand2", command=guardar)
    btn_save.pack(pady=20, anchor="w")




def pantalla_inicio():

    global entry_user, entry_pass
    
    for w in principal.winfo_children(): w.destroy()
    principal.configure(bg=COLOR_FONDO)
    
   
    wrapper = tk.Frame(principal, bg=COLOR_FONDO)
    wrapper.place(relx=0.5, rely=0.5, anchor="center")

    
    tk.Label(wrapper, text="CINEMANIA", font=("Helvetica", 36, "bold"), fg=COLOR_ACENTO, bg=COLOR_FONDO).pack()
    tk.Label(wrapper, text="Bienvenido al Mejor Cine", font=("Arial", 10, "bold"), fg="#666", bg=COLOR_FONDO).pack(pady=(0, 40))

    
    frame_login = tk.Frame(wrapper, bg=COLOR_PANEL, padx=40, pady=40)
    frame_login.pack()

    tk.Label(frame_login, text="INICIAR SESIÓN", font=("Helvetica", 14, "bold"), fg="white", bg=COLOR_PANEL).pack(pady=(0, 25))
    
    
    tk.Label(frame_login, text="USUARIO", font=("Arial", 8, "bold"), fg="#AAA", bg=COLOR_PANEL).pack(anchor="w")
    entry_user = tk.Entry(frame_login, width=30)
    estilo_entry_moderno(entry_user) 
    entry_user.pack(pady=(5, 20), ipady=5)
    
    
    tk.Label(frame_login, text="CONTRASEÑA", font=("Arial", 8, "bold"), fg="#AAA", bg=COLOR_PANEL).pack(anchor="w")
    entry_pass = tk.Entry(frame_login, width=30, show="*")
    estilo_entry_moderno(entry_pass) 
    entry_pass.pack(pady=(5, 30), ipady=5)
    
def procesar_login(event=None):
    global vista_usuario
    try: sonidos.click(); 
    except: pass

    try:
        u_txt = entry_user.get()
        p_txt = entry_pass.get()
    except:
        return 

    rol = logica.validar_login(u_txt, p_txt)
    
    if rol:
        logica.vista_usuario = rol 

        if rol == "ADMIN":
            panel_administracion()
        else: 
            pantalla_funciones()
    else: 
        try: sonidos.error(); 
        except: pass
        messagebox.showerror("Error", "Credenciales incorrectas")


def pantalla_inicio():
    global entry_user, entry_pass, principal

    
    for w in principal.winfo_children(): w.destroy()
    principal.configure(bg=COLOR_FONDO)
    
    
    wrapper = tk.Frame(principal, bg=COLOR_FONDO)
    wrapper.place(relx=0.5, rely=0.5, anchor="center")

   
    tk.Label(wrapper, text="CINEMANIA", font=("Helvetica", 36, "bold"), fg=COLOR_ACENTO, bg=COLOR_FONDO).pack()
    tk.Label(wrapper, text="Bienvenido al Mejor Cine", font=("Arial", 10, "bold"), fg="#666", bg=COLOR_FONDO).pack(pady=(0, 40))

    frame_login = tk.Frame(wrapper, bg=COLOR_PANEL, padx=40, pady=40)
    frame_login.pack()

    tk.Label(frame_login, text="INICIAR SESIÓN", font=("Helvetica", 14, "bold"), fg="white", bg=COLOR_PANEL).pack(pady=(0, 25))
    
    
    tk.Label(frame_login, text="USUARIO", font=("Arial", 8, "bold"), fg="#AAA", bg=COLOR_PANEL).pack(anchor="w")
    entry_user = tk.Entry(frame_login, width=30)
    estilo_entry_moderno(entry_user) 
    entry_user.pack(pady=(5, 20), ipady=5)
    
    
    tk.Label(frame_login, text="CONTRASEÑA", font=("Arial", 8, "bold"), fg="#AAA", bg=COLOR_PANEL).pack(anchor="w")
    entry_pass = tk.Entry(frame_login, width=30, show="*")
    estilo_entry_moderno(entry_pass) 
    entry_pass.pack(pady=(5, 30), ipady=5)
    
   
    btn_in = tk.Button(frame_login, text="INGRESAR", bg=COLOR_ACENTO, fg="white", font=("Arial", 10, "bold"), relief="flat", width=28, height=2, command=procesar_login)
    btn_in.pack()
    
    
    principal.bind('<Return>', procesar_login)
    
    
    footer = tk.Frame(wrapper, bg=COLOR_FONDO, pady=20)
    footer.pack()
    
    tk.Button(footer, text="Crear cuenta nueva", command=ventana_registro_nuevo, bg=COLOR_FONDO, fg="#888", relief="flat", font=("Arial", 9)).pack()
    tk.Button(footer, text="Salir del sistema", command=principal.quit, bg=COLOR_FONDO, fg="#444", relief="flat", font=("Arial", 9)).pack(pady=5)


def ir_a_pantalla_principal(pelicula_seleccionada): 
    global contenedor_asientos, lbl_accion_configuracion, lbl_contador_configuracion 
    
    logica.pelicula_actual = pelicula_seleccionada
    
    for elemento in principal.winfo_children(): 
        elemento.destroy()
    
    
    encabezado = tk.Frame(principal, bg=COLOR_PANEL, pady=15, height=80)
    encabezado.pack(fill="x")
    encabezado.pack_propagate(False)
    
    info_frame = tk.Frame(encabezado, bg=COLOR_PANEL)
    info_frame.pack(side="left", padx=20)
    
    tk.Label(info_frame, text=logica.pelicula_actual['titulo'], font=("Helvetica", 18, "bold"), bg=COLOR_PANEL, fg=COLOR_ACENTO).pack(anchor="w")
    tk.Label(info_frame, text=f"Sala: {logica.pelicula_actual.get('id', '-')} | Hora: {logica.pelicula_actual.get('hora','--:--')}", font=FONT_NORMAL, bg=COLOR_PANEL, fg="#AAA").pack(anchor="w")

    control_frame = tk.Frame(encabezado, bg=COLOR_PANEL)
    control_frame.pack(side="right", padx=20)
    
    lbl_contador_configuracion = tk.Label(control_frame, text="Calculando...", font=FONT_BOLD, fg="white", bg=COLOR_PANEL)
    lbl_contador_configuracion.pack(anchor="e")
    
    tk.Button(control_frame, text="Cambiar Película", command=pantalla_funciones, bg="#444", fg="white", relief="flat", font=("Arial", 8)).pack(anchor="e", pady=2)

    
    zona_central = tk.Frame(principal, bg=COLOR_FONDO)
    zona_central.pack(expand=True, fill="both")

    menu_izquierdo = tk.Frame(zona_central, bg=COLOR_PANEL, width=250)
    menu_izquierdo.pack(side="left", fill="y", padx=0)
    menu_izquierdo.pack_propagate(False)
    
    tk.Label(menu_izquierdo, text="MENÚ ACCIONES", font=("Arial", 9, "bold"), fg="#666", bg=COLOR_PANEL).pack(pady=(20,10), anchor="w", padx=15)
    
    def crear_boton_menu(padre, texto, comando, color_bg=COLOR_BOTON, color_fg="white"):
        btn = tk.Button(padre, text=texto, bg=color_bg, fg=color_fg, 
                        font=("Segoe UI", 10), relief="flat", activebackground=COLOR_ACENTO, activeforeground="white",
                        command=comando, anchor="w", padx=15, height=2)
        btn.pack(fill="x", pady=2, padx=5)

    if logica.vista_usuario in ["EMPLEADO", "ADMIN"]:
        crear_boton_menu(menu_izquierdo, "🛒 Vender entrada", lambda: cambiar_modo("Vender entrada."))
        crear_boton_menu(menu_izquierdo, "📅 Reservar asiento", lambda: cambiar_modo("Reservar asiento."))
        crear_boton_menu(menu_izquierdo, "🔓 Cancelar/Liberar", lambda: cambiar_modo("Cancelar/liberar."))
        
        tk.Frame(menu_izquierdo, height=1, bg="#444").pack(fill="x", pady=10, padx=10)
        
        crear_boton_menu(menu_izquierdo, "🔍 Buscar reserva", reservas.buscar_reserva, "#2C3E50")
        crear_boton_menu(menu_izquierdo, "📊 Historial ventas", archivos.mostrar_reporte_csv, "#2C3E50")
        
        
    else:
        crear_boton_menu(menu_izquierdo, "🎫 Comprar entrada", lambda: cambiar_modo("Vender entrada."), "#2E7D32")
        crear_boton_menu(menu_izquierdo, "📅 Reservar asiento", lambda: cambiar_modo("Reservar asiento."))

    tk.Frame(menu_izquierdo, bg=COLOR_PANEL).pack(expand=True)
    
    cmd_volver = pantalla_inicio
    txt_volver = "⬅ Cerrar Sesión"
    if logica.vista_usuario == "ADMIN":
        cmd_volver = panel_administracion
        txt_volver = "⬅ Volver al Panel Admin"

    crear_boton_menu(menu_izquierdo, txt_volver, cmd_volver, "black")
    tk.Label(menu_izquierdo, text="v2.0 Cinema System", fg="#444", bg=COLOR_PANEL, font=("Arial", 7)).pack(pady=5)

    contenedor_asientos_wrapper = tk.Frame(zona_central, bg=COLOR_FONDO)
    contenedor_asientos_wrapper.pack(side="right", expand=True, fill="both", padx=20, pady=20)
    
    contenedor_asientos = tk.Frame(contenedor_asientos_wrapper, bg=COLOR_FONDO)
    contenedor_asientos.place(relx=0.5, rely=0.5, anchor="center")

    barra_estado = tk.Frame(principal, bg="#000", height=30)
    barra_estado.pack(fill="x", side="bottom")
    
    lbl_accion_configuracion = tk.Label(barra_estado, text="Seleccione una opción del menú.", font=("Segoe UI", 10), bg="#000", fg="#AAA")
    lbl_accion_configuracion.pack(side="left", padx=10)
    
    logica.inicializar_sala()
    dibujar_sala()



def ventana_registro_empleado():
    reg_win = tk.Toplevel()
    reg_win.title("Registrar Empleado")
    reg_win.geometry("400x500")
    reg_win.configure(bg=COLOR_FONDO)
    reg_win.grab_set()

    tk.Label(reg_win, text="NUEVO EMPLEADO", font=("Helvetica", 16, "bold"), fg=COLOR_ACENTO, bg=COLOR_FONDO).pack(pady=(30, 20))
    tk.Label(reg_win, text="Crea un usuario para cajeros/Empleados.", font=("Arial", 10), fg="#888", bg=COLOR_FONDO).pack(pady=(0, 20))

    def crear_campo(lbl):
        tk.Label(reg_win, text=lbl, fg="#AAA", bg=COLOR_FONDO, font=("Arial", 9)).pack(anchor="w", padx=40)
        e = tk.Entry(reg_win, width=35, bg=COLOR_INPUT, fg="white", relief="flat")
        e.pack(pady=(5, 15), ipady=4, padx=40)
        return e

    e_nombre = crear_campo("Nombre Completo")
    e_cedula = crear_campo("Cédula")
    e_user   = crear_campo("Usuario de acceso")
    e_pass   = crear_campo("Contraseña")
    e_pass.config(show="*")

    def guardar_empleado():
        exito, msg = logica.crear_usuario_empleado(
            e_nombre.get(), e_cedula.get(), e_user.get(), e_pass.get()
        )
        if exito:
            messagebox.showinfo("Empleado Registrado", msg)
            reg_win.destroy()
        else:
            messagebox.showerror("Error", msg)

    
    tk.Button(reg_win, text="REGISTRAR EMPLEADO", bg="#2E7D32", fg="white", font=("Arial", 10, "bold"), width=25, relief="flat", command=guardar_empleado).pack(pady=30)



def ventana_registro_nuevo():
    reg_win = tk.Toplevel()
    reg_win.title("Registro de Cliente")
    reg_win.geometry("400x550")
    reg_win.configure(bg=COLOR_FONDO)
    reg_win.grab_set()
    
    tk.Label(reg_win, text="CREAR CUENTA", font=("Helvetica", 18, "bold"), fg=COLOR_ACENTO, bg=COLOR_FONDO).pack(pady=(30, 20))
    
    def crear_campo(lbl):
        tk.Label(reg_win, text=lbl, fg="#AAA", bg=COLOR_FONDO, font=("Arial", 9)).pack(anchor="w", padx=40)
        e = tk.Entry(reg_win, width=35, bg=COLOR_INPUT, fg="white", relief="flat")
        e.pack(pady=(5, 15), ipady=4, padx=40)
        return e

    e_nombre  = crear_campo("Nombre Completo")
    e_cedula  = crear_campo("Cédula")
    e_correo  = crear_campo("Correo Electrónico")
    e_user    = crear_campo("Usuario")
    e_pass    = crear_campo("Contraseña")
    e_pass.config(show="*")

    def guardar_nuevo():
        exito, msg = logica.registrar_cliente_completo(
            e_nombre.get(), e_cedula.get(), e_correo.get(), e_user.get(), e_pass.get()
        )
        if exito:
            messagebox.showinfo("Bienvenido a CINEMANIA", msg)
            reg_win.destroy()
        else:
            messagebox.showerror("Error", msg)

    tk.Button(reg_win, text="REGISTRARME", bg=COLOR_ACENTO, fg="white", font=("Arial", 10, "bold"), width=25, relief="flat", command=guardar_nuevo).pack(pady=30)

def iniciar_app():
    global principal
    principal = tk.Tk()
    principal.title("CINEMANIA")
    try: principal.state('zoomed')
    except: principal.geometry("1080x720")
    principal.configure(bg=COLOR_FONDO)
    try: sonidos.intro(); 
    except: pass
    pantalla_inicio()
    principal.mainloop()