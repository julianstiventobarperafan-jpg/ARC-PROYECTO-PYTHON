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

def ver_evidencias_documentales(db, usuario):
    while True:
        limpiar()
        print(C.CYAN + "\n=== VER EVIDENCIAS DOCUMENTALES Y CALIFICACIONES ===\n" + C.RESET)
        cursor = db.cursor(dictionary=True)
        
        try:
            # 1. Listar las autoevaluaciones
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
            
            mostrar_detalle_evidencias(db, id_auto)
            
        except Exception as e:
            print(C.RED + f"Error: {e}" + C.RESET)
            input("Presione Enter para volver...")
            return

def mostrar_detalle_evidencias(db, id_auto):
    limpiar()
    print(C.CYAN + f"\n=== DETALLE DE EVIDENCIAS (Autoevaluación #{id_auto}) ===\n" + C.RESET)
    cursor = db.cursor(dictionary=True)
    
    try:
        # 2. Consultamos los documentos subidos y sus asignaciones
        sql = """
            SELECT 
                i.id_item,
                i.descripcion_item,
                ed.nombreDocumental,
                u.nombres AS nombre_evaluador,
                u.apellidos AS apellido_evaluador,
                r.nombreRol AS cargo_evaluador,
                a.estado,
                a.nota
            FROM evidencias_documentales ed
            JOIN item i ON ed.idEvidencia_FK = i.id_item
            LEFT JOIN asignacion_evaluacion a ON a.id_evidencia_docFK = i.id_item
            LEFT JOIN usuarios u ON a.id_usuarioFK = u.id
            LEFT JOIN rol r ON a.id_cargoFK = r.idRol
            ORDER BY i.id_item
        """
        cursor.execute(sql)
        resultados = cursor.fetchall()
        
        if not resultados:
            print(C.YELLOW + "No hay evidencias documentales subidas ni asignadas aún." + C.RESET)
            input("Presione Enter para volver...")
            return

        # Agrupamos por ítem para que no se vea repetitivo
        item_actual = None
        for r in resultados:
            if r['id_item'] != item_actual:
                print(C.BOLD + f"\n[ÍTEM #{r['id_item']}] {r['descripcion_item'][:60]}..." + C.RESET)
                print(f"  📄 Documento: {r['nombreDocumental']}")
                print("  " + "-"*50)
                item_actual = r['id_item']
            
            if r['nombre_evaluador']:
                # Si el evaluador existe
                estado_color = C.GREEN if r['estado'] == 'calificada' else C.YELLOW
                nota_texto = f"{r['nota']}" if r['nota'] is not None else "Sin calificar"
                
                print(f"  👤 Evaluador: {r['nombre_evaluador']} {r['apellido_evaluador']} ({r['cargo_evaluador']})")
                print(f"     Estado: {estado_color}{r['estado']}{C.RESET} | Nota: {nota_texto}")
            else:
                print(C.RED + "  ⚠️ Documento cargado, pero SIN ASIGNAR a ningún evaluador." + C.RESET)
                
    except Exception as e:
        print(C.RED + f"Error al consultar: {e}" + C.RESET)
        
    input("\nPresione Enter para volver...")