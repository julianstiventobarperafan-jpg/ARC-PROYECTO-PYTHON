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

PONDERACIONES = {1: 5, 2: 10, 3: 15, 4: 15, 5: 10, 6: 10, 7: 15, 8: 10, 9: 10}

def ver_resultados_finales(db, usuario):
    limpiar()
    print(C.CYAN + "\n=== RESULTADOS Y PONDERACIÓN FINAL ===\n" + C.RESET)
    cursor = db.cursor(dictionary=True)
    
    # Listar autoevaluaciones
    cursor.execute("SELECT idAutoevaluacion, codigoRegistro FROM autoevaluacion")
    autos = cursor.fetchall()
    
    if not autos:
        print(C.RED + "No hay autoevaluaciones." + C.RESET)
        input("Presione Enter...")
        return

    for a in autos:
        print(f"[{a['idAutoevaluacion']}] {a['codigoRegistro']}")
        
    id_auto = input("\nSeleccione la autoevaluación (0 para volver): ").strip()
    if id_auto == '0': return
    
    try:
        # Buscamos el idRegistro asociado a esa autoevaluación
        cursor.execute("SELECT idRegistro_FK FROM autoevaluacion WHERE idAutoevaluacion = %s", (id_auto,))
        res_reg = cursor.fetchone()
        if not res_reg:
            print(C.RED + "Autoevaluación no válida." + C.RESET)
            input("Presione Enter..."); return
        id_reg = res_reg['idRegistro_FK']

        # Consultamos los promedios de las condiciones
        sql = """
            SELECT c.idCondicion, c.nombreCondicion, 
                   COALESCE(vpc.promedio_condicion, 0) as nota_condicion
            FROM condiciones c
            LEFT JOIN v_promedio_condicion vpc ON c.idCondicion = vpc.id_condicion
            ORDER BY c.idCondicion
        """
        cursor.execute(sql)
        condiciones = cursor.fetchall()
        
        print("\n" + "="*85)
        print(f"{'CONDICIÓN':<45} | {'NOTA':<5} | {'PESO':<5} | {'APORTE'}")
        print("="*85)
        
        nota_final_ponderada = 0
        
        for cond in condiciones:
            id_c = cond['idCondicion']
            nombre = cond['nombreCondicion'][:43] # Cortar para que quepa
            nota = float(cond['nota_condicion'])
            peso = PONDERACIONES.get(id_c, 0)
            
            if nota == 0:
                print(f"{nombre:<45} | {'S/N':<5} | {peso:>3}% | {'0.00'}")
                continue
                
            aporte = (nota * peso) / 100
            nota_final_ponderada += aporte
            
            color = C.GREEN if nota >= 4.0 else (C.YELLOW if nota >= 3.5 else C.RED)
            print(color + f"{nombre:<45} | {nota:.2f}  | {peso:>3}% | {aporte:.2f}" + C.RESET)
            
        print("="*85)
        
        # Resultado Final
        # Nota: Usamos la vista v_nota_final_programa para verificar nuestro cálculo manual
        cursor.execute("SELECT nota_ponderada_final FROM v_nota_final_programa WHERE idRegistro = %s", (id_reg,))
        res_final = cursor.fetchone()
        
        if res_final and res_final['nota_ponderada_final']:
            nota_bd = float(res_final['nota_ponderada_final'])
            color_final = C.GREEN if nota_bd >= 4.0 else C.RED
            estado = "CUMPLE" if nota_bd >= 4.0 else "NO CUMPLE"
            
            print(C.BOLD + f"NOTA FINAL (Calculada por la BD): {color_final}{nota_bd:.2f} / 5.00" + C.RESET)
            print(C.BOLD + f"ESTADO DEL REGISTRO CALIFICADO: {color_final}{estado}" + C.RESET)
        else:
            print(C.YELLOW + "Aún no hay calificaciones suficientes para generar la nota final." + C.RESET)
        
    except Exception as e:
        print(C.RED + f"Error al calcular: {e}" + C.RESET)
        
    input("\nPresione Enter para volver...")