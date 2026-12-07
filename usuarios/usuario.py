import hashlib

class Usuario:
    def __init__(self, db):
        self.db = db

    def cifrar_clave(self, clave):
        return hashlib.sha256(clave.encode('utf-8')).hexdigest()

    def existe(self, email):
        cursor = self.db.cursor()
        cursor.execute("SELECT id FROM usuarios WHERE email = %s", (email,))
        return cursor.fetchone() is not None

    def registrar(self, nombres, apellidos, email, password, tipo_doc, num_doc, id_regional, id_centro, id_rol):
        cursor = self.db.cursor()
        clave_cifrada = self.cifrar_clave(password)
        
        sql = """
            INSERT INTO usuarios (nombres, apellidos, email, password, tipoDocumento, identificacion, idRegional_FK, idCentro_FK, idRol_FK) 
            VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s)
        """
        try:
            cursor.execute(sql, (nombres, apellidos, email, clave_cifrada, tipo_doc, num_doc, id_regional, id_centro, id_rol))
            self.db.commit()
            return True
        except Exception as e:
            self.db.rollback()
            print(f"\n[Error al registrar en BD]: {e}")
            return False

    def identificar(self, email, password):
        cursor = self.db.cursor(dictionary=True)
        clave_cifrada = self.cifrar_clave(password)
        
        # AQUÍ ESTÁ LA CORRECCIÓN: Usamos idCentro_FK y idRol_FK como en tu imagen
        sql = """
            SELECT u.id, u.nombres, u.idCentro_FK as id_centro, u.idRol_FK as id_rol 
            FROM usuarios u
            WHERE u.email = %s AND u.password = %s
        """
        cursor.execute(sql, (email, clave_cifrada))
        usuario = cursor.fetchone()
        
        if usuario:
            # Buscamos el nombre del rol usando idRol
            cursor.execute("SELECT nombreRol FROM rol WHERE idRol = %s", (usuario['id_rol'],))
            rol_db = cursor.fetchone()
            usuario['nombreRol'] = rol_db['nombreRol'] if rol_db else "Desconocido"
                
            return usuario
            
        return None