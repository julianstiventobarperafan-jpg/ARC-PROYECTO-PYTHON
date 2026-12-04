import os
from colorama import Fore, Style
from sqlalchemy import text
from datetime import date, datetime
from usuarios.conexion import SessionLocal

def limpiar_pantalla():
    os.system('cls' if os.name == 'nt' else 'clear')

# --- ACCIÓN 1: AGREGAR REGISTRO CALIFICADO ---
def agregar_registro(session):
    limpiar_pantalla()
    print(Fore.CYAN + "\n=== AGREGAR NUEVO REGISTRO CALIFICADO ===\n")
    
    programas = session.execute(text("SELECT idPrograma, nombrePrograma FROM programas")).fetchall()
    if not programas:
        print(Fore.RED + "No hay programas. Cree uno primero.")
        input("\nPresiona Enter para volver...")
        return
        
    for p in programas:
        print(f"[{p[0]}] - {p[1]}")
        
    id_prog = input("\nIngrese el ID del programa: ")
    
    programa_existe = next((p for p in programas if str(p[0]) == id_prog), None)
    if not programa_existe:
        print(Fore.RED + f"\nError: El programa con ID {id_prog} no existe.")
        input("\nPresiona Enter para volver...")
        return

    codigo = input("Ingrese el código del registro (Ej: RC-2024-001): ")
    fecha_inicio_str = input("Ingrese fecha de inicio (AAAA-MM-DD): ")
    
    try:
        fecha_inicio_dt = datetime.strptime(fecha_inicio_str, "%Y-%m-%d").date()
        # Calculamos 7 años después
        fecha_fin_dt = fecha_inicio_dt.replace(year=fecha_inicio_dt.year + 7)
        
        fecha_ini = fecha_inicio_dt.strftime("%Y-%m-%d")
        fecha_fin = fecha_fin_dt.strftime("%Y-%m-%d")
        
        print(Fore.CYAN + f"\n📅 El registro finalizará automáticamente el: {fecha_fin}")
        
    except ValueError:
        print(Fore.RED + "\nError: Formato de fecha incorrecto. Use AAAA-MM-DD.")
        input("\nPresiona Enter para volver...")
        return
    
    try:
        check_codigo = session.execute(text(f"SELECT codigoRegistro FROM registro_calificado WHERE codigoRegistro = '{codigo}'")).fetchone()
        if check_codigo:
            print(Fore.RED + f"\nError: El código '{codigo}' ya está registrado.")
        else:
            query = text("""
                INSERT INTO registro_calificado (codigoRegistro, fechaInicio, fechaFin, idPrograma_FK)
                VALUES (:codigo, :f_ini, :f_fin, :id_prog)
            """)
            session.execute(query, {
                "codigo": codigo, "f_ini": fecha_ini, "f_fin": fecha_fin, "id_prog": id_prog
            })
            session.commit()
            print(Fore.GREEN + "\n¡Registro Calificado agregado exitosamente!")
    except Exception as e:
        session.rollback()
        print(Fore.RED + f"\nError al guardar: {e}")
    
    input("\nPresiona Enter para volver...")

# --- ACCIÓN 2: CONSULTAR REGISTRO CALIFICADO ---
def consultar_registro(session):
    limpiar_pantalla()
    print(Fore.CYAN + "\n=== CONSULTAR REGISTRO CALIFICADO ===\n")
    
    query = text("""
        SELECT p.idPrograma, p.nombrePrograma, r.codigoRegistro, r.fechaInicio, r.fechaFin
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
            print(f"  -> RC: {r[2]} | Inicio: {r[3]} | Fin: {r[4]}")
        else:
            print("  -> Sin Registro Calificado asignado.")
        print("-" * 40)
        
    input("\nPresiona Enter para volver...")

# --- ACCIÓN 3: NUEVA - AGREGAR AUTOEVALUACIÓN ---
def agregar_autoevaluacion(session):
    limpiar_pantalla()
    print(Fore.CYAN + "\n=== AGREGAR AUTOEVALUACIÓN ===\n")
    
    # Traemos los registros calificados y calculamos el tiempo transcurrido
    query = text("""
        SELECT r.idRegistro, r.codigoRegistro, r.fechaInicio, r.fechaFin, p.nombrePrograma
        FROM registro_calificado r
        JOIN programas p ON r.idPrograma_FK = p.idPrograma
    """)
    registros = session.execute(query).fetchall()
    
    if not registros:
        print(Fore.RED + "No hay Registros Calificados creados. Agregue uno primero.")
        input("\nPresiona Enter para volver...")
        return

    print("Registros disponibles:")
    for reg in registros:
        # Calculamos el tiempo que lleva el registro
        f_inicio = reg[2]
        hoy = date.today()
        tiempo_transcurrido = hoy.year - f_inicio.year - ((hoy.month, hoy.day) < (f_inicio.month, f_inicio.day))
        
        print(f"[{reg[0]}] {reg[1]} | Programa: {reg[4]}")
        print(f"     Fecha Inicio: {f_inicio} | Fin: {reg[3]} | Tiempo transcurrido: {tiempo_transcurrido} años")
        print("-" * 50)

    id_reg = input("\nIngrese el ID del Registro Calificado para crear la Autoevaluación (0 para volver): ")
    if id_reg == '0': return
    
    # Validamos que el ID exista
    reg_seleccionado = next((r for r in registros if str(r[0]) == id_reg), None)
    if not reg_seleccionado:
        print(Fore.RED + "\nError: Registro no válido.")
        input("\nPresiona Enter para volver...")
        return

    nombre_auto = input("Ingrese el nombre de esta autoevaluación (Ej: Autoeval 2026-1): ")
    hoy_str = date.today().strftime("%Y-%m-%d")
    
    try:
        query_insert = text("""
            INSERT INTO autoevaluacion (nombreAutoevaluacion, idRegistro_FK, fechaAutoevaluacion)
            VALUES (:nombre, :id_reg, :fecha)
        """)
        session.execute(query_insert, {"nombre": nombre_auto, "id_reg": id_reg, "fecha": hoy_str})
        session.commit()
        
        print(Fore.GREEN + "\n¡Autoevaluación creada exitosamente!")
        print(Fore.CYAN + "\n--- CONDICIONES ASOCIADAS ---")
        
        # Mostramos las condiciones
        condiciones = session.execute(text("SELECT idCondicion, nombreCondicion FROM condiciones")).fetchall()
        for c in condiciones:
            print(f"[{c[0]}] {c[1]}")
            
    except Exception as e:
        session.rollback()
        print(Fore.RED + f"\nError al crear la autoevaluación: {e}")
        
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
    
    confirmacion = input(Fore.RED + f"¿Seguro de eliminar el programa {id_prog}? (s/n): ")
    if confirmacion.lower() == 's':
        try:
            session.execute(text(f"DELETE FROM programas WHERE idPrograma = {id_prog}"))
            session.commit()
            print(Fore.GREEN + "\nPrograma eliminado exitosamente.")
        except Exception as e:
            session.rollback()
            print(Fore.RED + f"\nNo se pudo eliminar: {e}")
    
    input("\nPresiona Enter para volver...")

# --- MENÚ PRINCIPAL DE CALIDAD ---
def menu_calidad(usuario):
    session = SessionLocal()
    while True:
        limpiar_pantalla()
        print(Fore.MAGENTA + Style.BRIGHT + "====================================")
        print(Fore.MAGENTA + Style.BRIGHT + "   PANEL DE ASEGURAMIENTO DE CALIDAD ")
        print(Fore.MAGENTA + Style.BRIGHT + "====================================\n")
        print(f"Bienvenido/a, {usuario.nombres}.\n")
        
        print("Acciones de aseguramiento de la calidad:")
        print("1. Agregar un registro calificado")
        print("2. Consultar un registro calificado")
        print("3. Agregar una autoevaluación")
        print("4. Eliminar programa")
        print("5. Salir")
        
        opcion = input("\nSelecciona una opción (1-5): ")
        
        if opcion == '1':
            agregar_registro(session)
        elif opcion == '2':
            consultar_registro(session)
        elif opcion == '3':
            agregar_autoevaluacion(session)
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