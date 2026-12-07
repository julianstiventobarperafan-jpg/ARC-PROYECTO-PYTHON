import os
from config import conexion
from usuarios.acciones import registrar_usuario, iniciar_sesion, C
from calidad.calidad import menu_calidad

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
                # --- AQUÍ ESTÁ EL CAMBIO: AHORA ES EL ROL 2 ---
                if int(usuario['id_rol']) == 2: 
                    menu_calidad(database, usuario)
                else:
                    print(C.YELLOW + f"\n--> Cargando menú de {usuario['nombreRol']}..." + C.RESET)
                    input("Presiona Enter para volver...")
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