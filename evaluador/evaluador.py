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

def menu_evaluador(db, usuario):
    while True:
        limpiar()
        print(C.CYAN + C.BOLD + f"===== PANEL EVALUADOR: {usuario['nombres']} =====" + C.RESET)
        print("1 - Ver mis evidencias asignadas")
        print("2 - Calificar una evidencia")
        print("3 - Salir")
        
        opcion = input("\nElige una opción: ").strip()

        if opcion == '1':
            ver_mis_asignaciones(db, usuario)
        elif opcion == '2':
            calificar_evidencia(db, usuario)
        elif opcion == '3':
            break
        else:
            print(C.RED + "Opción inválida." + C.RESET)
            input("Presione Enter para continuar...")

def ver_mis_asignaciones(db, usuario):
    limpiar()
    print(C.CYAN + "\n=== MIS EVIDENCIAS ASIGNADAS ===\n" + C.RESET)
    cursor = db.cursor(dictionary=True)
    
    sql = """
        SELECT a.id_asignacion, i.descripcion_item, ed.nombreDocumental, a.estado, a.nota, a.observacion
        FROM asignacion_evaluacion a
        JOIN item i ON a.id_evidencia_docFK = i.id_item
        LEFT JOIN evidencias_documentales ed ON i.id_item = ed.idEvidencia_FK
        WHERE a.id_usuarioFK = %s
    """
    cursor.execute(sql, (usuario['id'],))
    asignaciones = cursor.fetchall()
    
    if not asignaciones:
        print(C.YELLOW + "No tienes evidencias asignadas actualmente." + C.RESET)
    else:
        for a in asignaciones:
            estado_color = C.GREEN if a['estado'] == 'calificada' else C.YELLOW
            print(f"[{a['id_asignacion']}] Ítem: {a['descripcion_item'][:50]}...")
            print(f"     Documento: {a['nombreDocumental'] if a['nombreDocumental'] else 'Sin documento'}")
            print(f"     Estado: {estado_color}{a['estado']}{C.RESET}")
            if a['nota'] is not None:
                print(f"     Nota: {a['nota']} | Obs: {a['observacion']}")
            print("-" * 40)
            
    input("\nPresione Enter para volver...")

def calificar_evidencia(db, usuario):
    limpiar()
    print(C.CYAN + "\n=== CALIFICAR EVIDENCIA ===\n" + C.RESET)
    cursor = db.cursor(dictionary=True)
    
    sql = """
        SELECT a.id_asignacion, i.descripcion_item, ed.nombreDocumental
        FROM asignacion_evaluacion a
        JOIN item i ON a.id_evidencia_docFK = i.id_item
        LEFT JOIN evidencias_documentales ed ON i.id_item = ed.idEvidencia_FK
        WHERE a.id_usuarioFK = %s AND a.estado = 'pendiente'
    """
    cursor.execute(sql, (usuario['id'],))
    pendientes = cursor.fetchall()
    
    if not pendientes:
        print(C.YELLOW + "No tienes evidencias pendientes por calificar." + C.RESET)
        input("Presione Enter para volver...")
        return

    for p in pendientes:
        print(f"[{p['id_asignacion']}] {p['descripcion_item'][:60]}...")
        print(f"    Documento: {p['nombreDocumental']}")
        
    try:
        id_asig = int(input("\nSeleccione el ID de la asignación a calificar: "))
        asignacion = next((p for p in pendientes if p['id_asignacion'] == id_asig), None)
        
        if not asignacion:
            print(C.RED + "ID no válido." + C.RESET)
            input("Presione Enter...")
            return
            
        print(C.YELLOW + "\nEscala de valoración (0.0 a 5.0):" + C.RESET)
        print("  0.00 - 2.99: No se cumple")
        print("  3.00 - 3.49: Insatisfactoriamente")
        print("  3.50 - 3.99: Aceptablemente")
        print("  4.00 - 4.49: Alto grado")
        print("  4.50 - 5.00: Plenamente")
        
        nota = float(input("\nIngrese la nota (0-5): "))
        if nota < 0 or nota > 5:
            print(C.RED + "Nota fuera de rango." + C.RESET)
            input("Presione Enter...")
            return
            
        observacion = input("Ingrese una observación (opcional): ")
        
        sql_update = """
            UPDATE asignacion_evaluacion 
            SET estado = 'calificada', nota = %s, observacion = %s 
            WHERE id_asignacion = %s AND id_usuarioFK = %s
        """
        cursor.execute(sql_update, (nota, observacion, id_asig, usuario['id']))
        db.commit()
        
        print(C.GREEN + f"\n¡Evidencia calificada con {nota} exitosamente!" + C.RESET)
        
    except ValueError:
        print(C.RED + "Formato inválido." + C.RESET)
    except Exception as e:
        db.rollback()
        print(C.RED + f"Error: {e}" + C.RESET)
        
    input("\nPresione Enter para volver...")