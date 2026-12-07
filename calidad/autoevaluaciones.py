from datetime import date
from dateutil.relativedelta import relativedelta

class C:
    CYAN = '\033[96m'
    GREEN = '\033[92m'
    RED = '\033[91m'
    YELLOW = '\033[93m'
    RESET = '\033[0m'
    BOLD = '\033[1m'

def crear_autoevaluacion(db, usuario):
    print(C.CYAN + "\n=== CREAR AUTOEVALUACIÓN ===\n" + C.RESET)
    cursor = db.cursor(dictionary=True)
    
    # 1. Listar los Registros Calificados del centro del usuario
    try:
        sql = """
            SELECT r.idRegistro, r.codigoRegistro, r.fechaInicio, p.nombrePrograma
            FROM registro_calificado r
            JOIN programas p ON r.idPrograma_FK = p.idPrograma
            WHERE p.idCentro_FK = %s
        """
        cursor.execute(sql, (usuario['id_centro'],))
        registros = cursor.fetchall()
        
        if not registros:
            print(C.RED + "No hay Registros Calificados en tu centro. Crea uno primero." + C.RESET)
            input("Presione Enter para volver...")
            return

        print("Registros Calificados disponibles:")
        for r in registros:
            print(f"[{r['idRegistro']}] {r['codigoRegistro']} - {r['nombrePrograma']} (Inicio: {r['fechaInicio']})")
            
        id_rc = int(input("\nSeleccione el ID del Registro Calificado: "))
        
        # 2. Verificar cuántas autoevaluaciones existen ya para ese RC
        cursor.execute("SELECT COUNT(*) as cant FROM autoevaluacion WHERE idRegistro_FK = %s", (id_rc,))
        cant_auto = cursor.fetchone()['cant']
        
        if cant_auto >= 2:
            print(C.RED + "\nEste Registro Calificado ya tiene las 2 autoevaluaciones permitidas." + C.RESET)
            input("Presione Enter para volver...")
            return
            
        numero_auto = cant_auto + 1 # Será 1 o 2
        
        # 3. Calcular la fecha programada (30 o 60 meses)
        # Buscamos la fecha de inicio de ese RC
        rc_seleccionado = next((r for r in registros if r['idRegistro'] == id_rc), None)
        f_inicio = rc_seleccionado['fechaInicio']
        if hasattr(f_inicio, 'date'): f_inicio = f_inicio.date()
        
        meses = 30 if numero_auto == 1 else 60
        f_programada = f_inicio + relativedelta(months=meses)
        
        nombre_auto = f"Autoevaluación {numero_auto} - {rc_seleccionado['codigoRegistro']}"
        
        print(C.YELLOW + f"\nCreando {nombre_auto}")
        print(f"Fecha programada (Inicio + {meses} meses): {f_programada}" + C.RESET)
        
        # 4. Insertar la Autoevaluación
        sql_insert = """
            INSERT INTO autoevaluacion (nombreAutoevaluacion, idRegistro_FK, fechaAutoevaluacion, fecha_programada, estado_autoevaluacion) 
            VALUES (%s, %s, %s, %s, 'en_curso')
        """
        cursor.execute(sql_insert, (nombre_auto, id_rc, date.today(), f_programada))
        id_auto = cursor.lastrowid # Obtenemos el ID de la autoevaluación recién creada
        
        # 5. MAGIA: Copiar la plantilla de evidencia_rol a autoevaluacion_evidencia_rol
        # (Asumiendo que ya tienes la tabla evidencia_rol con los 164 registros)
        try:
            sql_copia = """
                INSERT INTO autoevaluacion_evidencia_rol (id_autoFK, id_evidenciaFK, id_rolFK, evaluadores)
                SELECT %s, id_evidenciaFK, id_rolFK, 1 
                FROM evidencia_rol
            """
            cursor.execute(sql_copia, (id_auto,))
            print(C.GREEN + "\n¡Plantilla de roles de evidencias copiada exitosamente!" + C.RESET)
        except Exception as e:
            print(C.YELLOW + f"\nAviso: No se pudo copiar la plantilla de evidencia_rol. Detalle: {e}" + C.RESET)
            
        db.commit()
        print(C.GREEN + f"\n¡{nombre_auto} creada exitosamente! Ahora puedes subir documentos." + C.RESET)
        
    except Exception as e:
        db.rollback()
        print(C.RED + f"\nError al crear la autoevaluación: {e}" + C.RESET)
        
    input("\nPresione Enter para volver...")