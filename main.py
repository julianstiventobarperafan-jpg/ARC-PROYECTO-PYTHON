import os
from colorama import init, Fore, Style
from usuarios.acciones import registrar_usuario, iniciar_sesion

init(autoreset=True)

def limpiar_pantalla():
    os.system('cls' if os.name == 'nt' else 'clear')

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
            if iniciar_sesion():
                input("\nPresiona Enter para continuar...")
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