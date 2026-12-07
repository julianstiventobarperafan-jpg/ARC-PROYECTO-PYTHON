import os
from usuarios.usuario import Usuario

class C:
    CYAN = '\033[96m'
    GREEN = '\033[92m'
    RED = '\033[91m'
    YELLOW = '\033[93m'
    RESET = '\033[0m'
    BOLD = '\033[1m'

def pedir_texto(mensaje):
    while True:
        valor = input(mensaje).strip()
        if valor: return valor
        print(C.RED + "Este campo no puede estar vacío." + C.RESET)

def registrar_usuario(db):
    print(C.CYAN + "\n=== REGISTRO DE NUEVO USUARIO ===" + C.RESET)
    u = Usuario(db)
    
    nombres = pedir_texto("Nombres: ")
    apellidos = pedir_texto("Apellidos: ")
    email = pedir_texto("Correo Electrónico: ")
    
    if u.existe(email):
        print(C.RED + "Error: El correo ya está registrado." + C.RESET)
        return

    password = pedir_texto("Contraseña: ")
    tipo_doc = pedir_texto("Tipo de Documento (CC/TI): ").upper()
    num_doc = pedir_texto("Número de Documento: ")

    cursor = db.cursor(dictionary=True)
    
    # --- 1. SELECCIONAR REGIONAL ---
    cursor.execute("SELECT idRegional, nombreRegional FROM regional")
    regionales = cursor.fetchall()
    
    print(C.YELLOW + "\n--- SELECCIONE REGIONAL ---" + C.RESET)
    for r in regionales:
        print(f"{r['idRegional']}. {r['nombreRegional']}")
    
    try:
        id_reg = int(pedir_texto("Opción: "))
    except ValueError:
        print(C.RED + "Opción inválida." + C.RESET); return

    # --- 2. FILTRAR CENTROS POR REGIONAL ---
    cursor.execute("SELECT idCentro, nombreCentro FROM centros WHERE idRegional_FK = %s", (id_reg,))
    centros = cursor.fetchall()

    print(C.YELLOW + "\n--- SELECCIONE CENTRO ---" + C.RESET)
    for c in centros:
        print(f"{c['idCentro']}. {c['nombreCentro']}")
    
    try:
        id_centro = int(pedir_texto("Opción: "))
    except ValueError:
        print(C.RED + "Opción inválida." + C.RESET); return

    # --- 3. SELECCIONAR ROL (¡CORREGIDA LA INDENTACIÓN!) ---
    cursor.execute("SELECT idRol as id, nombreRol as nombre FROM rol")
    roles = cursor.fetchall()

    print(C.YELLOW + "\n--- SELECCIONE ROL ---" + C.RESET)
    for r in roles:
        print(f"{r['id']}. {r['nombre']}")
        
    try:
        id_rol = int(pedir_texto("Opción: "))
    except ValueError:
        print(C.RED + "Opción inválida." + C.RESET); return

    # 4. Validación de correo
    if id_rol in [1, 10] and not email.endswith('@sena.edu.co'):
        print(C.RED + "\nError: Los roles administrativos exigen correo @sena.edu.co" + C.RESET)
        return

    # 5. Guardar en la Base de Datos
    if u.registrar(nombres, apellidos, email, password, tipo_doc, num_doc, id_reg, id_centro, id_rol):
        print(C.GREEN + "\n¡Usuario registrado exitosamente!" + C.RESET)
    else:
        print(C.RED + "\nError al guardar el usuario." + C.RESET)

def iniciar_sesion(db):
    print(C.CYAN + "\n=== INICIAR SESIÓN ===" + C.RESET)
    u = Usuario(db)
    
    email = pedir_texto("Correo Electrónico: ")
    password = pedir_texto("Contraseña: ")

    datos_usuario = u.identificar(email, password)
    
    if datos_usuario:
        # FORZAMOS EL ID DEL ROL A ENTERO PARA EVITAR ERRORES
        datos_usuario['id_rol'] = int(datos_usuario['id_rol'])
        print(C.GREEN + f"\n¡Bienvenido/a, {datos_usuario['nombres']}!" + C.RESET)
        return datos_usuario 
    else:
        print(C.RED + "\nError: Correo o contraseña incorrectos." + C.RESET)
        return None

    if datos_usuario:
        datos_usuario['id_rol'] = int(datos_usuario['id_rol']) # Forzar entero
        print(C.GREEN + f"\n¡Bienvenido/a, {datos_usuario['nombres']}!" + C.RESET)
        return datos_usuario