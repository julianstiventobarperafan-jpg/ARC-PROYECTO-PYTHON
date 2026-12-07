import os
from datetime import date

class C:
    CYAN = '\033[96m'
    GREEN = '\033[92m'
    RED = '\033[91m'
    YELLOW = '\033[93m'
    RESET = '\033[0m'
    BOLD = '\033[1m'

def limpiar():
    os.system('cls' if os.name == 'nt' else 'clear')

def menu_subir_evidencias(db, usuario):
    while True:
        limpiar()
        print(C.CYAN + "\n=== SUBIR EVIDENCIAS DOCUMENTALES ===\n" + C.RESET)
        cursor = db.cursor(dictionary=True)
        
        try:
            # Mostramos el ID, el código de registro y la fecha
            sql = """
                SELECT idAutoevaluacion, codigoRegistro, fechaAutoevaluacion 
                FROM autoevaluacion 
                WHERE estado_autoevaluacion = 'en_curso'
            """
            cursor.execute(sql)
            autos = cursor.fetchall()
            
            if not autos:
                print(C.RED + "No hay autoevaluaciones registradas." + C.RESET)
                input("Presione Enter para volver...")
                return

            print("Seleccione una Autoevaluación:")
            for a in autos:
                print(f"[{a['idAutoevaluacion']}] Código: {a['codigoRegistro']} | Fecha: {a['fechaAutoevaluacion']}")
                
            id_auto = input("\nID de la autoevaluación (0 para volver): ").strip()
            if id_auto == '0': break
            
            menu_condiciones(db, usuario, id_auto)
            
        except Exception as e:
            print(C.RED + f"Error al buscar autoevaluaciones: {e}" + C.RESET)
            input("Presione Enter para volver...")
            return

def menu_condiciones(db, usuario, id_auto):
    while True:
        limpiar()
        print(C.CYAN + f"\n=== CONDICIONES (Autoevaluación #{id_auto}) ===\n" + C.RESET)
        cursor = db.cursor(dictionary=True)
        
        # 2. Listamos las 9 condiciones
        cursor.execute("SELECT idCondicion, nombreCondicion FROM condiciones")
        condiciones = cursor.fetchall()

        for c in condiciones:
            print(f"[{c['idCondicion']}] {c['nombreCondicion']}")
            
        id_cond = input("\nSeleccione la condición (0 para volver): ").strip()
        if id_cond == '0': break
        
        menu_items(db, usuario, id_auto, id_cond)

def menu_items(db, usuario, id_auto, id_cond):
    while True:
        limpiar()
        print(C.CYAN + f"\n=== ÍTEMS DE LA CONDICIÓN #{id_cond} ===\n" + C.RESET)
        cursor = db.cursor(dictionary=True)
        
        # 3. Listamos los ítems de la condición (usando tu tabla 'items')
        cursor.execute("SELECT id_item, descripcion_item FROM item WHERE id_condicionFK = %s", (id_cond,))
        items = cursor.fetchall()

        if not items:
            print(C.YELLOW + "No hay ítems registrados para esta condición." + C.RESET)
            input("Presione Enter para volver...")
            return

        for i in items:
            print(f"[{i['id_item']}] {i['descripcion_item'][:60]}...")
            
        id_item = input("\nSeleccione el ÍTEM (0 para volver): ").strip()
        if id_item == '0': break
        
        subir_documento_simulado(db, usuario, id_auto, id_item)

def subir_documento_simulado(db, usuario, id_auto, id_item):
    limpiar()
    print(C.CYAN + f"\n=== SUBIR EVIDENCIA AL ÍTEM #{id_item} ===\n" + C.RESET)
    cursor = db.cursor()
    
    nombre_archivo = input("Escriba el nombre del archivo (Ej: evidencia.pdf): ")
    tipo_archivo = input("Escriba el tipo de archivo (Ej: PDF, Imagen, Excel): ")
    
    if nombre_archivo and tipo_archivo:
        try:
            # 4. Guardamos usando TUS nombres de columnas exactos
            sql = """
                INSERT INTO evidencias_documentales 
                (nombreDocumental, tipoArchivo, rutaArchivo, fechaDocumental, idEvidencia_FK) 
                VALUES (%s, %s, %s, %s, %s)
            """
            cursor.execute(sql, (nombre_archivo, tipo_archivo, f"C:/documentos/{nombre_archivo}", date.today(), id_item))
            db.commit()
            print(C.GREEN + f"\n¡Documento '{nombre_archivo}' subido exitosamente!" + C.RESET)
        except Exception as e:
            db.rollback()
            print(C.RED + f"\nError al guardar: {e}" + C.RESET)
    else:
        print(C.RED + "Datos inválidos." + C.RESET)
        
    input("\nPresione Enter para volver...")