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
    
    try:
        # 1. Listar Registros Calificados
        sql = """
            SELECT r.idRegistro, r.codigoRegistro, r.fechaInicio, p.nombrePrograma
            FROM registro_calificado r
            JOIN programas p ON r.idPrograma_FK = p.idPrograma
            WHERE p.idCentro_FK = %s
        """
        cursor.execute(sql, (usuario['id_centro'],))
        registros = cursor.fetchall()
        
        if not registros:
            print(C.RED + "No hay Registros Calificados en tu centro." + C.RESET)
            input("Presione Enter para volver...")
            return

        print("Registros Calificados disponibles:")
        for r in registros:
            print(f"[{r['idRegistro']}] {r['codigoRegistro']} - {r['nombrePrograma']}")
            
        id_rc = int(input("\nSeleccione el ID del Registro Calificado: "))
        
        # 2. Contar autoevaluaciones existentes
        cursor.execute("SELECT COUNT(*) as cant FROM autoevaluacion WHERE idRegistro_FK = %s", (id_rc,))
        cant_auto = cursor.fetchone()['cant']
        
        if cant_auto >= 2:
            print(C.RED + "\nEste RC ya tiene 2 autoevaluaciones." + C.RESET)
            input("Presione Enter para volver...")
            return
            
        numero_auto = cant_auto + 1
        
        # 3. Calcular fecha programada
        rc_seleccionado = next((r for r in registros if r['idRegistro'] == id_rc), None)
        f_inicio = rc_seleccionado['fechaInicio']
        if hasattr(f_inicio, 'date'): f_inicio = f_inicio.date()
        
        meses = 30 if numero_auto == 1 else 60
        f_programada = f_inicio + relativedelta(months=meses)
        
        # 4. Insertar usando CODIGO REGISTRO (que sí existe en tu tabla)
        codigo_auto = f"AUTO-{numero_auto}-{rc_seleccionado['codigoRegistro']}"
        
        print(C.YELLOW + f"\nCreando autoevaluación: {codigo_auto}")
        print(f"Fecha programada (+{meses} meses): {f_programada}" + C.RESET)
        
        sql_insert = """
            INSERT INTO autoevaluacion (codigoRegistro, idRegistro_FK, fechaAutoevaluacion, estado_autoevaluacion, fecha_programada) 
            VALUES (%s, %s, %s, 'en_curso', %s)
        """
        cursor.execute(sql_insert, (codigo_auto, id_rc, date.today(), f_programada))
        id_auto = cursor.lastrowid
        
        # 5. Copiar plantilla
        try:
            sql_copia = """
                INSERT INTO autoevaluacion_evidencia_rol (id_autoFK, id_evidenciaFK, id_rolFK, evaluadores)
                SELECT %s, id_evidenciaFK, id_rolFK, 1 
                FROM evidencia_rol
            """
            cursor.execute(sql_copia, (id_auto,))
            print(C.GREEN + "\n¡Plantilla copiada exitosamente!" + C.RESET)
        except Exception as e:
            print(C.YELLOW + f"\nAviso: {e}" + C.RESET)
            
        db.commit()
        print(C.GREEN + f"\n¡Autoevaluación {codigo_auto} creada!" + C.RESET)
        
    except Exception as e:
        db.rollback()
        print(C.RED + f"\nError: {e}" + C.RESET)
        
    input("\nPresione Enter para volver...")
    