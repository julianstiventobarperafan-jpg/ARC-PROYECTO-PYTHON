import os
import openpyxl

class C:
    CYAN = '\033[96m'
    GREEN = '\033[92m'
    RED = '\033[91m'
    YELLOW = '\033[93m'
    RESET = '\033[0m'
    BOLD = '\033[1m'

def limpiar():
    os.system('cls' if os.name == 'nt' else 'clear')

def menu_direccion_general(db, usuario):
    while True:
        limpiar()
        print(C.CYAN + C.BOLD + "===== MENÚ ASEGURAMIENTO DIRECCIÓN GENERAL =====" + C.RESET)
        print(" 1 - Listar programas de formación (a nivel nacional)")
        print(" 2 - Alertas nacionales de renovación")
        print(" 3 - Crear formato Excel para subir programas")
        print(" 4 - Cargar programas desde Excel")
        print(" 5 - Crear programa de formación manualmente") # <-- NUEVA OPCIÓN
        print(" 6 - Salir") # <-- Se corre el número de salida
        
        opcion = input("\nElige una opción: ").strip()

        if opcion == '1':
            listar_programas_nacional(db)
        elif opcion == '2':
            alertas_nacionales(db)
        elif opcion == '3':
            crear_plantilla_excel()
        elif opcion == '4':
            cargar_programas_excel(db, usuario)
        elif opcion == '5':
            crear_programa_manual(db) # <-- LLAMADO A LA NUEVA FUNCIÓN
        elif opcion == '6':
            break
        else:
            print(C.RED + "Opción inválida." + C.RESET)
            input("Presione Enter...")

def listar_programas_nacional(db):
    limpiar()
    print(C.CYAN + "\n=== LISTADO NACIONAL DE PROGRAMAS ===\n" + C.RESET)
    cursor = db.cursor(dictionary=True)
    
    try:
        sql = """
            SELECT p.idPrograma, p.nombrePrograma, c.nombreCentro, r.nombreRegional
            FROM programas p
            JOIN centros c ON p.idCentro_FK = c.idCentro
            JOIN regional r ON c.idRegional_FK = r.idRegional
            ORDER BY r.nombreRegional, c.nombreCentro
        """
        cursor.execute(sql)
        programas = cursor.fetchall()
        
        for p in programas:
            print(f"[{p['idPrograma']}] {p['nombrePrograma']}")
            print(f"     Centro: {p['nombreCentro']} | Regional: {p['nombreRegional']}")
            
    except Exception as e:
        print(C.RED + f"Error: {e}" + C.RESET)
        
    input("\nPresione Enter para volver...")

def alertas_nacionales(db):
    limpiar()
    print(C.CYAN + "\n=== ALERTAS NACIONALES DE RENOVACIÓN ===\n" + C.RESET)
    cursor = db.cursor(dictionary=True)
    
    try:
        sql = """
            SELECT p.nombrePrograma, c.nombreCentro, r.fechaFin, r.codigoRegistro
            FROM registro_calificado r
            JOIN programas p ON r.idPrograma_FK = p.idPrograma
            JOIN centros c ON p.idCentro_FK = c.idCentro
            WHERE DATEDIFF(r.fechaFin, CURDATE()) <= 367
        """
        cursor.execute(sql)
        alertas = cursor.fetchall()
        
        if not alertas:
            print(C.GREEN + "No hay alertas de renovación en este momento." + C.RESET)
        else:
            for a in alertas:
                print(C.RED + f"⚠️ ALERTA: Programa {a['nombrePrograma']}" + C.RESET)
                print(f"   Centro: {a['nombreCentro']} | RC: {a['codigoRegistro']}")
                print(f"   Fecha Fin: {a['fechaFin']}")
                print("-" * 40)
                
    except Exception as e:
        print(C.RED + f"Error: {e}" + C.RESET)
        
    input("\nPresione Enter para volver...")

def crear_plantilla_excel():
    limpiar()
    print(C.CYAN + "\n=== CREANDO PLANTILLA EXCEL ===\n" + C.RESET)
    
    try:
        wb = openpyxl.Workbook()
        ws = wb.active
        ws.title = "Programas"
        
        ws.append(["Codigo Programa", "Nombre Programa", "Nivel Formacion", "ID Centro"])
        
        archivo = "plantilla_programas.xlsx"
        wb.save(archivo)
        
        print(C.GREEN + f"¡Plantilla creada exitosamente! Archivo: {archivo}" + C.RESET)
        print("Llénala con los datos y luego usa la opción 4 para cargarla.")
    except Exception as e:
        print(C.RED + f"Error al crear plantilla: {e}" + C.RESET)
        
    input("\nPresione Enter para volver...")

def cargar_programas_excel(db, usuario):
    limpiar()
    print(C.CYAN + "\n=== CARGAR PROGRAMAS DESDE EXCEL ===\n" + C.RESET)
    
    archivo = input("Ingrese el nombre del archivo Excel (ej: plantilla_programas.xlsx): ").strip()
    
    if not os.path.exists(archivo):
        print(C.RED + "El archivo no existe en la carpeta del proyecto." + C.RESET)
        input("Presione Enter para volver...")
        return
        
    try:
        wb = openpyxl.load_workbook(archivo)
        ws = wb.active
        
        cursor = db.cursor()
        contador = 0
        
        for row in ws.iter_rows(min_row=2, values_only=True):
            codigo, nombre, nivel, id_centro = row
            
            if codigo and nombre and id_centro:
                sql = """
                    INSERT INTO programas (codigo_programa, nombre_programa, nivel_formacion_programa, idCentro_FK) 
                    VALUES (%s, %s, %s, %s)
                """
                cursor.execute(sql, (codigo, nombre, nivel, id_centro))
                contador += 1
                
        db.commit()
        print(C.GREEN + f"\n¡Carga masiva exitosa! Se agregaron {contador} programas." + C.RESET)
        
    except Exception as e:
        db.rollback()
        print(C.RED + f"Error al cargar Excel: {e}" + C.RESET)
        
    input("\nPresione Enter para volver...")

# --- NUEVA FUNCIÓN ---
def crear_programa_manual(db):
    limpiar()
    print(C.CYAN + "\n=== CREAR PROGRAMA DE FORMACIÓN MANUAL ===\n" + C.RESET)
    cursor = db.cursor(dictionary=True)
    
    try:
        # 1. Mostrar centros disponibles
        cursor.execute("SELECT idCentro, nombreCentro FROM centros")
        centros = cursor.fetchall()
        
        if not centros:
            print(C.RED + "No hay centros registrados en el sistema." + C.RESET)
            input("Presione Enter para volver...")
            return
            
        print("Centros disponibles:")
        for c in centros:
            print(f"[{c['idCentro']}] {c['nombreCentro']}")
            
        id_centro = int(input("\nSeleccione el ID del Centro: "))
        
        # 2. Pedir datos del programa
        print(C.YELLOW + "\n--- Ingrese los datos del programa ---" + C.RESET)
        codigo = input("Código del programa: ")
        nombre = input("Nombre del programa: ")
        nivel = input("Nivel de formación (Ej: Tecnólogo): ")
        
        # 3. Insertar en la tabla programas
        # Asegúrate de que los nombres de las columnas coincidan con tu tabla
        sql = """
            INSERT INTO programas (codigo_programa, nombre_programa, nivel_formacion_programa, idCentro_FK)
            VALUES (%s, %s, %s, %s)
        """
        cursor.execute(sql, (codigo, nombre, nivel, id_centro))
        db.commit()
        
        print(C.GREEN + "\n¡Programa creado exitosamente!" + C.RESET)
        
    except Exception as e:
        db.rollback()
        print(C.RED + f"\nError al crear el programa: {e}" + C.RESET)
        
    input("\nPresione Enter para volver...")