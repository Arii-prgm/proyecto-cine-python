import unittest
import os
import csv
import sys
from unittest.mock import MagicMock
#Este es un pequeño bloque de segurida
#por si no se llegara a tener el archivo"archivos-py" lo simula para lapruebas.
sys.modules['archivos'] = MagicMock()

#Se importa los modulos que se vallan a usar
import logica
import reservas
import ventas

class TestSistemaCine(unittest.TestCase):

    def setUp(self):
        
        #Este se Ejecuta en cada prueba.
        #configura archivos temporales para no tocar la base de datos real
        #Crea Nombres de archivos de prueba
        self.temp_usuarios = "test_usuarios.csv"
        self.temp_clientes = "test_clientes.csv"
        self.temp_reservas = "test_reservas.csv"
        self.temp_ventas = "test_ventas.csv"

        #Redirigimos las rutas de los módulos a estos archivos temporales
        logica.RUTA_USUARIOS = self.temp_usuarios
        logica.RUTA_CLIENTES_DB = self.temp_clientes
        reservas.RUTA_RESERVAS = self.temp_reservas
        ventas.ARCHIVO_VENTAS = self.temp_ventas

        #Inicializamos variables globales de logica que el código necesita
        logica.sala = [["[L]" for _ in range(10)] for _ in range(10)]
        #Esto es como un ejemplo de una pelicula
        logica.pelicula_actual = {"id": "1", "titulo": "BATMAN", "hora": "18:00", "tarifa": 5.0}

        #Creamos archivos vacíos para empezar limpio
        for archivo in [self.temp_usuarios, self.temp_clientes, self.temp_reservas, self.temp_ventas]:
            with open(archivo, 'w', encoding='utf-8') as f:
                pass

    def tearDown(self):
       #Esta funcion es para que se ejecuta cada vez que termine una prueba
       #se limpie y ingresa otra.
        archivos_temp = [self.temp_usuarios, self.temp_clientes, self.temp_reservas, self.temp_ventas]
        for archivo in archivos_temp:
            if os.path.exists(archivo):
                os.remove(archivo)

   #Prueba de modulo logica.py
    
    def test_registro_cliente_exitoso(self):
        #Prueba que un cliente se registre correctamente con todos los datos.
        #juan perez etc...usuario de prueba
        exito, mensaje = logica.registrar_cliente_completo(
            "Juan Perez", "1111111111", "juan@mail.com", "juanp", "1234"
        )
        self.assertTrue(exito, f"El registro falló: {mensaje}")#en cada funcion
                     #estos print es por si acaso falla,mostrarlo en consola.
        
        # Verificamos que se haya escrito en el archivo simulado
        with open(self.temp_usuarios, 'r') as f:
            contenido = f.read()
        self.assertIn("juanp", contenido)

    def test_registro_cedula_invalida(self):
        #Prueba que rechace cédulas que no tengan 10 dígitos.
        exito, mensaje = logica.registrar_cliente_completo(
            "Juan", "123", "juan@mail.com", "juanp2", "1234"
        )
        self.assertFalse(exito, "Debería fallar con cédula corta")

    def test_login_correcto(self):
        #Prueba que el login funcione con un usuario recién creado.
        #Primero registramos
        logica.registrar_cliente_completo("Ana", "2222222222", "ana@mail.com", "ana_user", "pass123")
        
        #Intentamos loguearnos
        rol = logica.validar_login("ana_user", "pass123")
        self.assertEqual(rol, "CLIENTE", "El rol retornado debería ser CLIENTE")

    def test_login_incorrecto(self):
        #Prueba que el login falle con contraseña errónea
        logica.registrar_cliente_completo("Ana", "2222222222", "ana@mail.com", "ana_user", "pass123")
        rol = logica.validar_login("ana_user", "passINCORRECTA")
        self.assertIsNone(rol, "El login debería retornar None si la clave está mal")

  #Prueba de modulo de reserva

    def test_crear_y_buscar_reserva(self):
        #Aqui Prueba el ciclo completo: Crear reserva -> Guardar -> Leer
        pelicula = {"id": "1", "titulo": "TITANIC", "hora": "20:00"}
        
        #Registramos la  Reserva
        reservas.registrar_reserva(pelicula, "A1", "Carlos", "0999999999")
        
        #Verificamos si existe llamando a obtener_cedula
        cedula_recuperada = reservas.obtener_cedula_reserva(pelicula, "A1")
        self.assertEqual(cedula_recuperada, "0999999999")

    def test_eliminar_reserva(self):
        #Prueba que se pueda eliminar una reserva
        pelicula = {"id": "1", "titulo": "AVATAR", "hora": "15:00"}
        reservas.registrar_reserva(pelicula, "B5", "Maria", "0888888888")
        
        #Eliminamos
        resultado = reservas.eliminar_reserva(pelicula, "B5")
        self.assertTrue(resultado, "La función eliminar debería retornar True")
        
        #Verificamos que ya no exista
        cedula = reservas.obtener_cedula_reserva(pelicula, "B5")
        self.assertIsNone(cedula, "La reserva debería haber desaparecido")

    #Prueba de modulo venta

    def test_registrar_venta(self):
        #Verificamos que la venta se guarde en el historial.
        pelicula = {"id": "1", "titulo": "SHREK", "hora": "10:00", "tarifa": 4.50}
        
        ventas.registrar_venta(pelicula, "C3", "Luis", "0777777777")
        
        #Leemos el archivo temporal de ventas para ver si se escribió
        with open(self.temp_ventas, 'r', encoding='utf-8') as f:
            contenido = f.read()
            
        self.assertIn("SHREK", contenido)
        self.assertIn("C3", contenido)
        self.assertIn("0777777777", contenido)

    def test_eliminar_venta(self):
        #Verifica que se pueda borrar una venta del historial."""
        pelicula = {"id": "50", "titulo": "MATRIX", "hora": "22:00", "tarifa": 6.0}
        
        #Registramos
        ventas.registrar_venta(pelicula, "H1", "Neo", "0000000001")
        
        #Eliminamos
        resultado = ventas.eliminar_venta(pelicula, "H1")
        self.assertTrue(resultado)
        
        #Verificamos que el archivo esté vacío 
        with open(self.temp_ventas, 'r', encoding='utf-8') as f:
            contenido = f.read()
        self.assertNotIn("MATRIX", contenido)

if __name__ == '__main__':
    # Esto inicia las pruebas y muestra el resultado en consola
    print("Pruebas Unitarias")
    unittest.main()