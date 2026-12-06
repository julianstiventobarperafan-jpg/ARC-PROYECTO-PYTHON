from datetime import datetime, date, timedelta
from dateutil.relativedelta import relativedelta

class C:
    CYAN = '\033[96m'
    GREEN = '\033[92m'
    RED = '\033[91m'
    YELLOW = '\033[93m'
    RESET = '\033[0m'

def agregar_registro_calificado(db, usuario, programas):
    print(C.CYAN + "\n=== AGREGAR REGISTRO CALIFICADO ===\n" + C.RESET)
    cursor = db.cursor(dictionary=True)
    
    for p in programas:
        print(f"[{p['idPrograma']}] {p['nombrePrograma']}")
        
    try:
        id_prog = int(input("\nSeleccione el ID del programa: "))
        codigo = input("Ingrese el código del RC (Ej: RC-2024-001): ")
        fecha_inicio_str = input("Ingrese Fecha de Inicio (AAAA-MM-DD): ")
        
        f_inicio = datetime.strptime(fecha_inicio_str, "%Y-%m-%d").date()
        
        # Cálculos exactos de la guía
        f_fin = f_inicio.replace(year=f_inicio.year + 7) - timedelta(days=1)
        f_renovacion = f_fin - timedelta(days=367)
        
        f_auto1 = f_inicio + relativedelta(months=30)
        f_auto2 = f_inicio + relativedelta(months=60)
        
        print(C.YELLOW + f"\n📅 Fechas Calculadas:")
        print(f"   - Fin del RC (7 años - 1 día): {f_fin}")
        print(f"   - Límite de Renovación (-367 días): {f_renovacion}")
        print(f"   - Fecha Programada Autoevaluación 1 (+30 meses): {f_auto1}")
        print(f"   - Fecha Programada Autoevaluación 2 (+60 meses): {f_auto2}" + C.RESET)
        
        sql = """
            INSERT INTO registro_calificado (codigoRegistro, fechaInicio, fechaFin, idPrograma_FK) 
            VALUES (%s, %s, %s, %s)
        """
        cursor.execute(sql, (codigo, f_inicio, f_fin, id_prog))
        db.commit()
        print(C.GREEN + "\n¡Registro Calificado agregado exitosamente!" + C.RESET)
        
    except Exception as e:
        db.rollback()
        print(C.RED + f"\nError: {e}" + C.RESET)
    input("\nPresione Enter para volver...")

def consultar_registros(db, usuario):
    print(C.CYAN + "\n=== CONSULTAR REGISTROS Y ALERTAS ===\n" + C.RESET)
    cursor = db.cursor(dictionary=True)
    
    try:
        sql = """
            SELECT r.codigoRegistro, r.fechaInicio, r.fechaFin, p.nombrePrograma
            FROM registro_calificado r
            JOIN programas p ON r.idPrograma_FK = p.idPrograma
            WHERE p.idCentro_FK = %s
        """
        cursor.execute(sql, (usuario['id_centro'],))
        registros = cursor.fetchall()
        
        if not registros:
            print("No hay registros calificados.")
        else:
            hoy = date.today()
            for r in registros:
                print(f"Programa: {r['nombrePrograma']} | Código: {r['codigoRegistro']}")
                
                # CORRECCIÓN AQUÍ: Convertimos a fecha (sin hora) si viene como datetime
                f_inicio = r['fechaInicio'].date() if hasattr(r['fechaInicio'], 'date') else r['fechaInicio']
                f_fin = r['fechaFin'].date() if hasattr(r['fechaFin'], 'date') else r['fechaFin']
                
                print(f"  Inicio: {f_inicio} | Fin: {f_fin}")
                
                dias_restantes = (f_fin - hoy).days
                if dias_restantes <= 0:
                    print(C.RED + "  ESTADO: VENCIDO" + C.RESET)
                elif dias_restantes <= 367:
                    print(C.YELLOW + f"  ALERTA: Quedan {dias_restantes} días para renovar." + C.RESET)
                else:
                    print(C.GREEN + "  ESTADO: Vigente" + C.RESET)
                print("-" * 40)
    except Exception as e:
        print(C.RED + f"Error: {e}" + C.RESET)
    input("\nPresione Enter para volver...")