import os

class C:
    CYAN = '\033[96m'
    GREEN = '\033[92m'
    RED = '\033[91m'
    YELLOW = '\033[93m'
    RESET = '\033[0m'
    BOLD = '\033[1m'

def limpiar():
    os.system('cls' if os.name == 'nt' else 'clear')

def menu_asignar_evidencias(db, usuario):
    while True:
        limpiar()
        print(C.CYAN + "\n=== ASIGNAR EVIDENCIAS A EVALUADORES ===\n" + C.RESET)
        cursor = db.cursor(dictionary=True)
        
        try:
            cursor.execute("SELECT idAutoevaluacion, codigoRegistro FROM autoevaluacion")
            autos = cursor.fetchall()
            if not autos:
                print(C.RED + "No hay autoevaluaciones registradas." + C.RESET)
                input("Presione Enter para volver...")
                return

            print("Autoevaluaciones disponibles:")
            for a in autos:
                print(f"[{a['idAutoevaluacion']}] {a['codigoRegistro']}")
                
            id_auto = input("\nSeleccione el ID de la autoevaluación (0 para volver): ").strip()
            if id_auto == '0': break
            
            menu_condiciones_asignar(db, usuario, id_auto)
            
        except Exception as e:
            print(C.RED + f"Error: {e}" + C.RESET)
            input("Presione Enter para volver...")
            return

def menu_condiciones_asignar(db, usuario, id_auto):
    while True:
        limpiar()
        print(C.CYAN + f"\n=== CONDICIONES (Autoevaluación #{id_auto}) ===\n" + C.RESET)
        cursor = db.cursor(dictionary=True)
        
        cursor.execute("SELECT idCondicion, nombreCondicion FROM condiciones")
        condiciones = cursor.fetchall()

        for c in condiciones:
            print(f"[{c['idCondicion']}] {c['nombreCondicion']}")
            
        id_cond = input("\nSeleccione la condición (0 para volver): ").strip()
        if id_cond == '0': break
        
        menu_items_asignar(db, usuario, id_auto, id_cond)

def menu_items_asignar(db, usuario, id_auto, id_cond):
    while True:
        limpiar()
        print(C.CYAN + f"\n=== ÍTEMS DE LA CONDICIÓN #{id_cond} ===\n" + C.RESET)
        cursor = db.cursor(dictionary=True)
        
        try:
            cursor.execute("SELECT id_item, descripcion_item FROM item WHERE id_condicionFK = %s", (id_cond,))
            items = cursor.fetchall()

            if not items:
                print(C.YELLOW + "No hay ítems en esta condición." + C.RESET)
                input("Presione Enter para volver...")
                return

            print("Ítems y estado de carga de documento:")
            for i in items:
                cursor.execute("SELECT COUNT(*) as cant FROM evidencias_documentales WHERE idEvidencia_FK = %s", (i['id_item'],))
                tiene_doc = cursor.fetchone()['cant'] > 0
                
                estado = C.GREEN + "[Documento Cargado]" + C.RESET if tiene_doc else C.RED + "[Sin Documento]" + C.RESET
                print(f"[{i['id_item']}] {i['descripcion_item'][:40]}... {estado}")
                
            id_item = input("\nSeleccione el ÍTEM a asignar (0 para volver): ").strip()
            if id_item == '0': break
            
            cursor.execute("SELECT COUNT(*) as cant FROM evidencias_documentales WHERE idEvidencia_FK = %s", (id_item,))
            if cursor.fetchone()['cant'] == 0:
                print(C.RED + "\nError: No puedes asignar un ítem que no tiene documento cargado." + C.RESET)
                input("Presione Enter...")
                continue
                
            asignar_cargos(db, usuario, id_auto, id_item)
            
        except Exception as e:
            print(C.RED + f"Error: {e}" + C.RESET)
            input("Presione Enter para volver...")
            return

def asignar_cargos(db, usuario, id_auto, id_item):
    limpiar()
    print(C.CYAN + f"\n=== ASIGNAR 4 CARGOS AL ÍTEM #{id_item} ===\n" + C.RESET)
    cursor = db.cursor(dictionary=True)
    
    try:
        # --- AQUÍ ESTÁ LA CORRECCIÓN: Traemos los roles del 3 en adelante ---
        # Estos son los Instructores, Aprendices, Egresados, etc.
        cursor.execute("SELECT idRol, nombreRol FROM rol WHERE idRol >= 3") 
        cargos = cursor.fetchall()
        
        for turno in range(1, 5):
            print(C.YELLOW + f"\n--- Asignación #{turno} de 4 ---" + C.RESET)
            for c in cargos:
                print(f"[{c['idRol']}] {c['nombreRol']}")
                
            id_cargo = int(input("Seleccione el ID del cargo/rol: "))
            
            # Buscamos usuarios con ese rol en el mismo centro del que asigna
            cursor.execute("""
                SELECT id, nombres, apellidos 
                FROM usuarios 
                WHERE idRol_FK = %s AND idCentro_FK = %s
            """, (id_cargo, usuario['id_centro']))
            usuarios = cursor.fetchall()
            
            if not usuarios:
                print(C.RED + f"No hay usuarios registrados con el rol ID {id_cargo} en tu centro." + C.RESET)
                continue
                
            print("\nUsuarios disponibles:")
            for u in usuarios:
                print(f"[{u['id']}] {u['nombres']} {u['apellidos']}")
                
            id_user = int(input("Seleccione el ID del usuario: "))
            
            # Guardamos la asignación
            sql = """
                INSERT INTO asignacion_evaluacion (id_evidencia_docFK, id_usuarioFK, id_cargoFK, estado)
                VALUES (%s, %s, %s, 'pendiente')
            """
            cursor.execute(sql, (id_item, id_user, id_cargo))
            
        db.commit()
        print(C.GREEN + "\n¡Se han asignado los 4 evaluadores exitosamente!" + C.RESET)
        
    except Exception as e:
        db.rollback()
        print(C.RED + f"\nError al asignar: {e}" + C.RESET)
        
    input("\nPresione Enter para volver...")