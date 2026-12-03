import getpass
from colorama import Fore
from werkzeug.security import generate_password_hash, check_password_hash
from usuarios.conexion import SessionLocal
from usuarios.usuario import Usuario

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
    
    print(Fore.YELLOW + "\n--- SELECCIÓN DE PERFIL ---")
    print("Seleccione su Rol (1. Admin, 2. Aseg, 3. Evaluador): ")
    rol = input("Opción (1-3): ")
    
    print("Seleccione su Centro (1. Agropecuario, 2. Comercio, 3. CTPI): ")
    centro = input("Opción (1-3): ")
    
    print("Seleccione su Regional (1. Cauca): ")
    regional = input("Opción (1): ")
    
    if rol not in ['1', '2', '3'] or centro not in ['1', '2', '3'] or regional != '1':
        print(Fore.RED + "\nError: Selección no válida.")
        session.close()
        return

    existe = session.query(Usuario).filter((Usuario.email == email) | (Usuario.identificacion == identificacion)).first()
    if existe:
        print(Fore.RED + "\nError: El correo o la identificación ya están registrados.")
        session.close()
        return
    
    try:
        hash_pass = generate_password_hash(password)
        nuevo_user = Usuario(
            nombres=nombres, apellidos=apellidos, tipoDocumento=tipo_doc, 
            identificacion=identificacion, email=email, password=hash_pass,
            idRol_FK=int(rol), idCentro_FK=int(centro), idRegional_FK=int(regional)
        )
        session.add(nuevo_user)
        session.commit()
        print(Fore.GREEN + "\n¡Usuario registrado exitosamente!")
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
    
    if user:
        pass_bd = user.password.decode('utf-8') if isinstance(user.password, bytes) else user.password
        if check_password_hash(pass_bd, password):
            print(Fore.GREEN + f"\n¡Bienvenido/a, {user.nombres} {user.apellidos}!")
            session.close()
            return user
            
    print(Fore.RED + "\nError: Correo o contraseña incorrectos.")
    session.close()
    return None