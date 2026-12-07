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

# Ponderaciones oficiales
PONDERACIONES = {
    1: 5,
    2: 10,
    3: 15,
    4: 15,
    5: 10,
    6: 10,
    7: 15,
    8: 10,
    9: 10
}

def ver_resultados_finales(db, usuario):
    limpiar()
    print(C.CYAN + "\n=== RESULTADOS Y PONDERACIÓN FINAL ===\n" + C.RESET)
    cursor = db.cursor(dictionary=True)
    
    cursor.execute("SELECT idAutoevaluacion, codigoRegistro FROM autoevaluacion")
    autos = cursor.fetchall()
    
    if not autos:
        print(C.RED + "No hay autoevaluaciones." + C.RESET)
        input("Presione Enter...")
        return

    for a in autos:
        print(f"[{a['idAutoevaluacion']}] {a['codigoRegistro']}")
        
    id_auto = input("\nSeleccione la autoevaluación: ")
    
    try:
        # Consultamos la vista que promedia las condiciones
        sql = """
            SELECT c.idCondicion, c.nombreCondicion, 
                   COALESCE(vpc.promedio_condicion, 0) as nota_condicion
            FROM condiciones c
            LEFT JOIN v_promedio_condicion vpc ON c.idCondicion = vpc.id_condicion
        """
        cursor.execute(sql)
        condiciones = cursor.fetchall()
        
        print("\n" + "="*80)
        print(f"{'CONDICIÓN':<40} | {'NOTA':<5} | {'PESO':<5} | {'APORTE'}")
        print("="*80)
        
        nota_final_ponderada = 0
        
        for cond in condiciones:
            id_c = cond['idCondicion']
            nombre = cond['nombreCondicion'][:38]
            nota = float(cond['nota_condicion'])
            peso = PONDERACIONES.get(id_c, 0)
            
            if nota == 0:
                print(f"{nombre:<40} | {'S/N':<5} | {peso:>3}% | {'0.00'}")
                continue
                
            aporte = (nota * peso) / 100
            nota_final_ponderada += aporte
            
            color = C.GREEN if nota >= 4.0 else (C.YELLOW if nota >= 3.5 else C.RED)
            print(color + f"{nombre:<40} | {nota:.2f}  | {peso:>3}% | {aporte:.2f}" + C.RESET)
            
        print("="*80)
        
        color_final = C.GREEN if nota_final_ponderada >= 4.0 else C.RED
        estado = "CUMPLE" if nota_final_ponderada >= 4.0 else "NO CUMPLE"
        
        print(C.BOLD + f"NOTA FINAL DEL PROGRAMA: {nota_final_ponderada:.2f} / 5.00" + C.RESET)
        print(C.BOLD + color_final + f"ESTADO: {estado}" + C.RESET)
        
    except Exception as e:
        print(C.RED + f"Error al calcular: {e}" + C.RESET)
        
    input("\nPresione Enter para volver...")