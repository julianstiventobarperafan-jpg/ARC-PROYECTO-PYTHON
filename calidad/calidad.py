import os
from colorama import Fore, Style
from sqlalchemy import text
from datetime import date, datetime
from usuarios.conexion import SessionLocal

# Función para limpiar la pantalla de la consola (Windows usa 'cls', Mac/Linux 'clear')
def limpiar_pantalla():
    os.system('cls' if os.name == 'nt' else 'clear')

# --- ACCIÓN 1: ASIGNAR EVALUADORES ---
def asignar_evaluadores(session):
    limpiar_pantalla()
    print(Fore.CYAN + "\n=== ASIGNAR EVALUADORES A UN ÍTEM ===\n")
    
    # 1. Buscamos los ítems de evidencia en la base de datos
    items = session.execute(text("SELECT id_item, descripcion_item FROM items")).fetchall()
    if not items:
        print(Fore.RED + "No hay ítems registrados en la base de datos.")
        input("\nPresiona Enter para volver...")
        return
        
    print("Ítems disponibles:")
    for i in items:
        # Mostramos solo los primeros 50 caracteres para no saturar la pantalla
        print(f"[{i[0]}] - {i[1][:50]}...")
        
    id_item = input("\nIngrese el ID del ítem a asignar: ")
    
    # 2. Buscamos los usuarios y su rol para asignarlos como evaluadores
    print(Fore.CYAN + "\nUsuarios disponibles para asignar:")
    usuarios = session.execute(text("SELECT u.id, u.nombres, u.apellidos, r.nombreRol FROM usuarios u JOIN rol r ON u.idRol_FK = r.idRol")).fetchall()
    
    if not usuarios:
        print(Fore.RED + "No hay usuarios registrados.")
        input("\nPresiona Enter para volver...")
        return

    for u in usuarios:
        print(f"[{u[0]}] {u[1]} {u[2]} - Rol: {u[3]}")
        
    id_usuario = input("\nIngrese el ID del usuario que evaluará este ítem: ")
    
    # Verificamos que el usuario seleccionado exista
    usuario_sel = next((u for u in usuarios if str(u[0]) == id_usuario), None)
    if not usuario_sel:
        print(Fore.RED + "Usuario no válido.")
        input("\nPresiona Enter para volver...")
        return
        
    # Extraemos el nombre del rol y buscamos su ID correspondiente
    id_rol_nombre = usuario_sel[3]
    query_rol = text(f"SELECT idRol FROM rol WHERE nombreRol = '{id_rol_nombre}'")
    res_rol = session.execute(query_rol).fetchone()
    id_rolFK = res_rol[0] if res_rol else 3 # Si no lo encuentra, asigna 3 por defecto

    # 3. Guardamos la asignación en la tabla asignacion_carga
    try:
        query = text("""
            INSERT INTO asignacion_carga (id_itemFK, id_usuario_asignadoFK, id_rol_asignadoFK)
            VALUES (:item, :usuario, :rol)
        """)
        session.execute(query, {"item": id_item, "usuario": id_usuario, "rol": id_rolFK})
        session.commit()
        print(Fore.GREEN + "\n¡Evaluador asignado exitosamente al ítem!")
    except Exception as e:
        session.rollback()
        print(Fore.RED + f"\nError al asignar: {e}")
    
    input("\nPresiona Enter para volver...")

# --- ACCIÓN 2: AGREGAR REGISTRO CALIFICADO ---
def agregar_registro(session):
    limpiar_pantalla()
    print(Fore.CYAN + "\n=== AGREGAR NUEVO REGISTRO CALIFICADO ===\n")
    
    # 1. Traemos todos los programas de la base de datos
    programas = session.execute(text("SELECT idPrograma, nombrePrograma FROM programas")).fetchall()
    
    # Si no hay programas, avisamos y salimos de la función
    if not programas:
        print(Fore.RED + "No hay programas. Cree uno primero.")
        input("\nPresiona Enter para volver...")
        return
        
    # Mostramos los programas disponibles en pantalla
    for p in programas:
        print(f"[{p[0]}] - {p[1]}")
        
    # Pedimos al usuario que elija uno
    id_prog = input("\nIngrese el ID del programa: ")
    
    # VALIDACIÓN: Verificamos que el ID que escribió el usuario sí esté en la lista
    programa_existe = next((p for p in programas if str(p[0]) == id_prog), None)
    if not programa_existe:
        print(Fore.RED + f"\nError: El programa con ID {id_prog} no existe. Intente con uno de la lista.")
        input("\nPresiona Enter para volver...")
        return

    # Pedimos el código único del registro
    codigo = input("Ingrese el código del registro (Ej: RC-2024-001): ")
    
    # --- LÓGICA DE CÁLCULO AUTOMÁTICO DE FECHAS ---
    # Solo le pedimos al usuario la fecha de inicio
    fecha_inicio_str = input("Ingrese fecha de inicio (AAAA-MM-DD): ")
    
    try:
        # 1. Convertimos el texto que escribió el usuario (ej: "2020-10-10") a un objeto de fecha real de Python
        fecha_inicio_dt = datetime.strptime(fecha_inicio_str, "%Y-%m-%d").date()
        
        # 2. Calculamos la fecha de fin sumando exactamente 7 años al año de inicio
        # El método .replace() mantiene el mismo mes y día, solo altera el año
        fecha_fin_dt = fecha_inicio_dt.replace(year=fecha_inicio_dt.year + 7)
        
        # 3. Volvemos a convertir las fechas a texto (formato AAAA-MM-DD) para poder guardarlas en MySQL
        fecha_ini = fecha_inicio_dt.strftime("%Y-%m-%d")
        fecha_fin = fecha_fin_dt.strftime("%Y-%m-%d")
        
        # Mostramos en pantalla la fecha calculada para que el usuario sepa cuándo termina
        print(Fore.CYAN + f"\n📅 El registro finalizará automáticamente el: {fecha_fin}")
        
    except ValueError:
        # Si el usuario escribe algo que no es una fecha (ej: "2020/10/10" o letras), atrapamos el error
        print(Fore.RED + "\nError: El formato de la fecha es incorrecto. Debe ser AAAA-MM-DD (Ej: 2024-12-31).")
        input("\nPresiona Enter para volver...")
        return
    
    # --- GUARDADO EN LA BASE DE DATOS ---
    try:
        # Verificamos que el código (ej: RC-2024-001) no se haya usado antes
        check_codigo = session.execute(text(f"SELECT codigoRegistro FROM registro_calificado WHERE codigoRegistro = '{codigo}'")).fetchone()
        
        if check_codigo:
            print(Fore.RED + f"\nError: El código '{codigo}' ya está registrado. Intente con otro.")
        else:
            # Si todo está bien, ejecutamos la consulta SQL para insertar el registro
            query = text("""
                INSERT INTO registro_calificado (codigoRegistro, fechaInicio, fechaFin, idPrograma_FK)
                VALUES (:codigo, :f_ini, :f_fin, :id_prog)
            """)
            # Pasamos los datos reales a la consulta
            session.execute(query, {
                "codigo": codigo, 
                "f_ini": fecha_ini, 
                "f_fin": fecha_fin, 
                "id_prog": id_prog
            })
            # Confirmamos los cambios en la base de datos
            session.commit()
            print(Fore.GREEN + "\n¡Registro Calificado agregado exitosamente!")
            
    except Exception as e:
        # Si hay un error (por ejemplo, llave foránea), deshacemos los cambios para no dañar la BD
        session.rollback()
        print(Fore.RED + f"\nError al guardar en la base de datos: {e}")
    
    input("\nPresiona Enter para volver...")

# --- ACCIÓN 3: CONSULTAR REGISTRO Y CREAR AUTOEVALUACIÓN ---
def consultar_registro(session):
    limpiar_pantalla()
    print(Fore.CYAN + "\n=== CONSULTAR REGISTRO CALIFICADO ===\n")
    
    # Traemos los programas junto con su registro calificado si lo tienen
    query = text("""
        SELECT p.idPrograma, p.nombrePrograma, r.idRegistro, r.codigoRegistro, r.fechaInicio, r.fechaFin
        FROM programas p
        LEFT JOIN registro_calificado r ON p.idPrograma = r.idPrograma_FK
    """)
    resultados = session.execute(query).fetchall()
    
    if not resultados:
        print(Fore.RED + "No hay programas registrados.")
        input("\nPresiona Enter para volver...")
        return
        
    for r in resultados:
        print(f"Programa: {r[1]} (ID: {r[0]})")
        if r[2]:
            print(f"  -> RC: {r[3]} | Inicio: {r[4]} | Fin: {r[5]}")
        else:
            print("  -> Sin Registro Calificado asignado.")
        print("-" * 40)
        
    id_prog = input("\nIngrese el ID del programa para Crear Autoevaluación (o 0 para volver): ")
    if id_prog == '0': return
    
    # Llamamos a la función que crea la autoevaluación
    crear_autoevaluacion(session, id_prog)

def crear_autoevaluacion(session, id_programa):
    limpiar_pantalla()
    print(Fore.CYAN + "\n=== CREANDO AUTOEVALUACIÓN ===\n")
    
    # Buscamos el registro de ese programa
    query_rc = text(f"SELECT idRegistro FROM registro_calificado WHERE idPrograma_FK = {id_programa}")
    rc = session.execute(query_rc).fetchone()
    
    if not rc:
        print(Fore.RED + "Este programa no tiene Registro Calificado. Agregue uno primero.")
        input("\nPresiona Enter para volver...")
        return
        
    id_registro = rc[0]
    nombre_auto = input("Ingrese el nombre de esta autoevaluación (Ej: Autoeval 2026-1): ")
    hoy = date.today().strftime("%Y-%m-%d")
    
    try:
        # Insertamos la autoevaluación
        query = text("""
            INSERT INTO autoevaluacion (nombreAutoevaluacion, idRegistro_FK, fechaAutoevaluacion)
            VALUES (:nombre, :id_reg, :fecha)
        """)
        session.execute(query, {"nombre": nombre_auto, "id_reg": id_registro, "fecha": hoy})
        session.commit()
        
        print(Fore.GREEN + "\n¡Autoevaluación creada exitosamente!")
        print(Fore.CYAN + "\n--- CONDICIONES DEL REGISTRO CALIFICADO ---")
        
        # Traemos y listamos las 9 condiciones
        condiciones = session.execute(text("SELECT idCondicion, nombreCondicion FROM condiciones")).fetchall()
        for c in condiciones:
            print(f"[{c[0]}] {c[1]}")
            
    except Exception as e:
        session.rollback()
        print(Fore.RED + f"\nError al crear: {e}")
        
    input("\nPresiona Enter para volver...")

# --- ACCIÓN 4: ELIMINAR PROGRAMA ---
def eliminar_programa(session):
    limpiar_pantalla()
    print(Fore.CYAN + "\n=== ELIMINAR PROGRAMA ===\n")
    
    programas = session.execute(text("SELECT idPrograma, nombrePrograma FROM programas")).fetchall()
    if not programas:
        print(Fore.RED + "No hay programas para eliminar.")
        input("\nPresiona Enter para volver...")
        return

    for p in programas:
        print(f"[{p[0]}] - {p[1]}")
        
    id_prog = input("\nIngrese el ID del programa a eliminar (o 0 para cancelar): ")
    if id_prog == '0': return
    
    confirmacion = input(Fore.RED + f"¿Está seguro de eliminar el programa {id_prog}? (s/n): ")
    if confirmacion.lower() == 's':
        try:
            # Intentamos borrar el programa
            session.execute(text(f"DELETE FROM programas WHERE idPrograma = {id_prog}"))
            session.commit()
            print(Fore.GREEN + "\nPrograma eliminado exitosamente.")
        except Exception as e:
            session.rollback()
            print(Fore.RED + f"\nNo se pudo eliminar (puede tener datos asociados): {e}")
    
    input("\nPresiona Enter para volver...")

# --- MENÚ PRINCIPAL ---
def menu_calidad(usuario):
    session = SessionLocal()
    while True:
        limpiar_pantalla()
        print("====================================")
        print("   PANEL DE ASEGURAMIENTO DE CALIDAD ")
        print("====================================\n")
        print(f"Bienvenido/a, {usuario.nombres}.\n")
        
        print("Acciones de aseguramiento de la calidad:")
        print("1. Asignar evaluadores (asignar)")
        print("2. Agregar un registro calificado (agregar)")
        print("3. Consultar un registro calificado (mostrar)")
        print("4. Eliminar programa (eliminar)")
        print("5. Salir (salir)")
        
        opcion = input("\nSelecciona una opción (1-5): ")
        
        if opcion == '1':
            asignar_evaluadores(session)
        elif opcion == '2':
            agregar_registro(session)
        elif opcion == '3':
            consultar_registro(session) # <--- AQUÍ ESTABA EL PROBLEMA
        elif opcion == '4':
            eliminar_programa(session)
        elif opcion == '5':
            session.close()
            print(Fore.GREEN + "\nCerrando sesión...")
            input("Presiona Enter para volver al inicio...")
            break
        else:
            print(Fore.RED + "Opción no válida.")
            input("Presiona Enter para intentar de nuevo...")