import os
from calidad.registros import agregar_registro_calificado, consultar_registros

class C:
    CYAN = '\033[96m'
    GREEN = '\033[92m'
    RED = '\033[91m'
    YELLOW = '\033[93m'
    RESET = '\033[0m'
    BOLD = '\033[1m'

def limpiar():
    os.system('cls' if os.name == 'nt' else 'clear')

def menu_calidad(db, usuario):
    cursor = db.cursor(dictionary=True)
    
    while True:
        limpiar()
        print(C.CYAN + C.BOLD + "====================================" + C.RESET)
        print(C.CYAN + C.BOLD + "   PANEL DE ASEGURAMIENTO DE CALIDAD " + C.RESET)
        print(C.CYAN + C.BOLD + f"   Bienvenido/a: {usuario['nombres']}" + C.RESET)
        print(C.CYAN + C.BOLD + "====================================\n" + C.RESET)
        
        print("1. Agregar Registro Calificado a un Programa")
        print("2. Consultar Registros Calificados y Alertas")
        print("3. Crear Autoevaluación (Próximamente)")
        print("4. Salir")
        
        opcion = input("\nSeleccione una opción: ").strip()

        if opcion == '1':
            # Buscamos los programas del centro para pasárselos a la función
            try:
                cursor.execute("SELECT idPrograma, nombrePrograma FROM programas WHERE idCentro_FK = %s", (usuario['id_centro'],))
                programas = cursor.fetchall()
                if not programas:
                    print(C.RED + "No hay programas en tu centro. Pide a Dirección General que los cargue." + C.RESET)
                    input("Presione Enter...")
                else:
                    agregar_registro_calificado(db, usuario, programas)
            except Exception as e:
                print(C.RED + f"Error al buscar programas: {e}" + C.RESET)
                input("Presione Enter...")

        elif opcion == '2':
            consultar_registros(db, usuario)
            
        elif opcion == '3':
            print(C.YELLOW + "\n[En desarrollo] Aquí irá la creación de la autoevaluación y el reparto de las 41 evidencias." + C.RESET)
            input("Presione Enter para volver...")
            
        elif opcion == '4':
            break 
        else:
            print(C.RED + "Opción inválida." + C.RESET)
            input("Presione Enter para continuar...")