import os
from colorama import init, Fore, Style
from usuarios.acciones import registrar_usuario, iniciar_sesion
from calidad.calidad import menu_calidad 

init(autoreset=True)

def limpiar_pantalla():
    os.system('cls' if os.name == 'nt' else 'clear')

def menu_general(usuario):
    """Este menú es para Administradores (1) y Evaluadores (3)"""
    while True:
        limpiar_pantalla()
        print(Fore.CYAN + Style.BRIGHT + "====================================")
        print(Fore.CYAN + Style.BRIGHT + f"  SISTEMA AERC - USUARIO ESTÁNDAR   ")
        print(Fore.CYAN + Style.BRIGHT + "====================================\n")
        print(f"Bienvenido/a, {usuario.nombres}.\n")
        print(f"Tu rol en el sistema es: {usuario.idRol_FK} (1=Admin, 3=Evaluador)")
        
        print("\n1. Cerrar Sesión")
        
        opcion = input("\nSelecciona una opción (1): ")
        
        if opcion == '1':
            print(Fore.GREEN + "\nCerrando sesión...")
            input("Presiona Enter para volver al inicio...")
            break
        else:
            print(Fore.RED + "Opción no válida.")
            input("Presiona Enter para intentar de nuevo...")

def menu_usuario(usuario):
    # --- AQUÍ ESTÁ LA MAGIA DE LOS ROLES ---
    
    if usuario.idRol_FK == 2:
        # Si es Aseguramiento de Calidad, va al menú que creamos en la carpeta calidad
        menu_calidad(usuario)
    else:
        # Si es cualquier otro rol (Admin o Evaluador), va al menú general
        menu_general(usuario)

def menu_principal():
    while True:
        limpiar_pantalla()
        print(Fore.CYAN + Style.BRIGHT + "====================================")
        print(Fore.CYAN + Style.BRIGHT + "  SISTEMA AERC (MODO TERMINAL)      ")
        print(Fore.CYAN + Style.BRIGHT + "====================================\n")
        print("1. Iniciar Sesión")
        print("2. Registrarse")
        print("3. Salir")
        
        opcion = input("\nSelecciona una opción (1-3): ")
        
        if opcion == '1':
            usuario_logueado = iniciar_sesion()
            if usuario_logueado:
                input("\nPresiona Enter para entrar a tu panel...")
                menu_usuario(usuario_logueado) # <--- Se llama a la función que separa por roles
        elif opcion == '2':
            registrar_usuario()
            input("\nPresiona Enter para volver al menú...")
        elif opcion == '3':
            print("Saliendo del sistema...")
            break
        else:
            print(Fore.RED + "Opción no válida.")
            input("Presiona Enter para intentar de nuevo...")

if __name__ == '__main__':
    menu_principal()