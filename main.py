import os
from config import conexion
from usuarios.acciones import registrar_usuario, iniciar_sesion, C
from calidad.calidad import menu_calidad
from evaluador.evaluador import menu_evaluador 
from aseguramientoDG.DG import menu_direccion_general

def limpiar():
    os.system('cls' if os.name == 'nt' else 'clear')

def main():
    connect = conexion.conectar()
    database = connect[0]

    if not database:
        print(C.RED + "No se pudo conectar a la base de datos." + C.RESET)
        return

    while True:
        limpiar()
        print(C.CYAN + C.BOLD + "====================================" + C.RESET)
        print(C.CYAN + C.BOLD + "  SISTEMA AERC - REGISTRO CALIFICADO " + C.RESET)
        print(C.CYAN + C.BOLD + "====================================\n" + C.RESET)
        print("1. Registrarse")
        print("2. Iniciar Sesión")
        print("3. Salir")
        
        opcion = input("\nSelecciona una opción: ").strip()

        if opcion == '1':
            registrar_usuario(database)
            input("\nPresiona Enter para continuar...")
            
        elif opcion == '2':
            usuario = iniciar_sesion(database)
            if usuario:
                rol_id = int(usuario['id_rol'])
                
                if rol_id == 1: 
                    print(C.YELLOW + "\n--> Cargando menú de Administrador..." + C.RESET)
                    input("Presiona Enter...")
                    
                elif rol_id == 2: 
                    menu_calidad(database, usuario)
                
                # --- AQUÍ ESTÁ LA NUEVA VALIDACIÓN ---
                elif rol_id == 23: 
                    menu_direccion_general(database, usuario)
                    
                else: 
                    # Roles 3 al 22 (Instructor, Aprendiz, Egresado, etc.)
                    menu_evaluador(database, usuario)
            else:
                input("\nPresiona Enter para reintentar...")
                
        elif opcion == '3':
            print("Saliendo del sistema...")
            break
        else:
            print(C.RED + "Opción no válida." + C.RESET)
            input("Presiona Enter...")

if __name__ == "__main__":
    main()