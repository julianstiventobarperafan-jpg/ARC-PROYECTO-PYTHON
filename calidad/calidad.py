import os
from datetime import date
from calidad.registros import agregar_registro_calificado, consultar_registros
from calidad.autoevaluaciones import crear_autoevaluacion
from calidad.evidencias import menu_subir_evidencias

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
    
    # Obtenemos el nombre del rol desde la base de datos (o lo usamos directo)
    nombre_rol = usuario['nombreRol']
    
    while True:
        limpiar()
        # Encabezado estilo profesional
        print(C.CYAN + "Bienvenid@ " + usuario['nombres'] + f" ({nombre_rol})" + C.RESET)
        print(C.CYAN + f"Ingreso registrado el {date.today()}" + C.RESET)
        print("\n" + C.BOLD + "===== MENÚ ASEGURAMIENTO DE LA CALIDAD =====" + C.RESET)
        
        # Opciones del menú
        print(" 1 - Agregar Registro Calificado (automático)")
        print(" 2 - Consultar Registro Calificado")
        print(" 3 - Autoevaluaciones (crear, ver, fechas)")
        print(" 4 - Subir evidencias documentales (Próximamente)")
        print(" 5 - Ver evidencias documentales (Próximamente)")
        print(" 6 - Asignar evidencia a un usuario (Próximamente)")
        print(" 7 - Gestionar asignaciones (Próximamente)")
        print(" 8 - Alertas de renovación")
        print(" 9 - Panel del evaluador (Próximamente)")
        print(" 10 - Salir")
        
        opcion = input("\nElige una opción: ").strip()

        if opcion == '1':
            try:
                cursor.execute("SELECT idPrograma, nombrePrograma FROM programas WHERE idCentro_FK = %s", (usuario['id_centro'],))
                programas = cursor.fetchall()
                if not programas:
                    print(C.RED + "\nNo hay programas en tu centro. Contacta a Dirección General." + C.RESET)
                    input("Presione Enter...")
                else:
                    agregar_registro_calificado(db, usuario, programas)
            except Exception as e:
                print(C.RED + f"Error: {e}" + C.RESET)
                input("Presione Enter...")

        elif opcion == '2':
            consultar_registros(db, usuario)
            
        elif opcion == '3':
            # Aquí llamamos a la función de autoevaluaciones
            crear_autoevaluacion(db, usuario)
            
        elif opcion == '4':
            menu_subir_evidencias(db, usuario)
            
        elif opcion == '5':
            print(C.YELLOW + "\n[En construcción] Aquí veremos los archivos subidos." + C.RESET)
            input("Presione Enter para volver...")
            
        elif opcion == '6':
            print(C.YELLOW + "\n[En construcción] Aquí asignaremos evidencias a los usuarios." + C.RESET)
            input("Presione Enter para volver...")
            
        elif opcion == '7':
            print(C.YELLOW + "\n[En construcción] Aquí gestionaremos las asignaciones." + C.RESET)
            input("Presione Enter para volver...")
            
        elif opcion == '8':
            consultar_registros(db, usuario) # Reutilizamos la misma función que muestra alertas
            
        elif opcion == '9':
            print(C.YELLOW + "\n[En construcción] Aquí el evaluador calificará." + C.RESET)
            input("Presione Enter para volver...")
            
        elif opcion == '10':
            print(C.GREEN + "\nCerrando sesión..." + C.RESET)
            break 
        else:
            print(C.RED + "Opción inválida." + C.RESET)
            input("Presione Enter para continuar...")