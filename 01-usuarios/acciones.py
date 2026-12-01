import getpass
from colorama import Fore
from werkzeug.security import generate_password_hash, check_password_hash
import importlib

# Importamos dinámicamente por el nombre de la carpeta
modulo_conexion = importlib.import_module('01-usuarios.conex')
SessionLocal = modulo_conexion.SessionLocal

modulo_usuario = importlib.import_module('01-usuarios.usuario')
Usuario = modulo_usuario.Usuario

def registrar_usuario():
    session = SessionLocal()
    print(Fore.CYAN + "\n=== REGISTRO DE NUEVO USUARIO ===\n")
    
    nombres = input("Nombres: ")
    apellidos = input("Apellidos: ")
    tipo_doc = input("Tipo de Documento (CC/TI): ").upper()
    
    if tipo_doc not in ['CC', 'TI']:
        print(Fore.RED + "Error: Tipo de documento no válido. Debe ser CC o TI.")
        session.close()
        return

    identificacion = input("Número de Identificación: ")
    email = input("Correo Electrónico: ")
    password = getpass.getpass("Contraseña: ")
    
    existe = session.query(Usuario).filter((Usuario.email == email) | (Usuario.identificacion == identificacion)).first()
    if existe:
        print(Fore.RED + "\nError: El correo o la identificación ya están registrados.")
        session.close()
        return
    
    try:
        hash_pass = generate_password_hash(password)
        nuevo_user = Usuario(
            nombres=nombres, apellidos=apellidos, tipoDocumento=tipo_doc, 
            identificacion=identificacion, email=email, password=hash_pass
        )
        session.add(nuevo_user)
        session.commit()
        print(Fore.GREEN + "\n¡Usuario registrado exitosamente en MySQL!")
    except Exception as e:
        session.rollback()
        print(Fore.RED + f"\nError al registrar: {e}")
    finally:
        session.close()

def iniciar_sesion():
    session = SessionLocal()
    print(Fore.CYAN + "\n=== INICIAR SESIÓN ===\n")
    
    email = input("Correo Electrónico: ")
    password = getpass.getpass("Contraseña: ")
    
    user = session.query(Usuario).filter(Usuario.email == email).first()
    
    if user and check_password_hash(user.password, password):
        print(Fore.GREEN + f"\n¡Bienvenido/a, {user.nombres} {user.apellidos}!")
        session.close()
        return True
    else:
        print(Fore.RED + "\nError: Correo o contraseña incorrectos.")
        session.close()
        return False