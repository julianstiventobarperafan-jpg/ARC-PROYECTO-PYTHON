from sqlalchemy import Column, Integer, String, DateTime, Enum, ForeignKey
from sqlalchemy.orm import relationship
from datetime import datetime
from usuarios.conexion import Base

class Usuario(Base):
    __tablename__ = 'usuarios'
    
    id = Column(Integer, primary_key=True)
    nombres = Column(String(100), nullable=False)
    apellidos = Column(String(125), nullable=False)
    tipoDocumento = Column(Enum('CC', 'TI'), nullable=False)
    identificacion = Column(String(250), unique=True, nullable=False)
    email = Column(String(225), unique=True, nullable=False)
    password = Column(String(250), nullable=False)
    estado = Column(Enum('activo', 'inactivo'), default='activo')
    fecha = Column(DateTime, default=datetime.utcnow)
    
    idCentro_FK = Column(Integer, ForeignKey('centros.idCentro'), nullable=False)
    idRol_FK = Column(Integer, ForeignKey('roles.idRol'), nullable=False)
    idRegional_FK = Column(Integer, ForeignKey('regionales.idRegional'), nullable=False)

    # Relaciones para traer los nombres
    rol = relationship("Rol", backref="usuarios")
    centro = relationship("Centro", backref="usuarios")
    regional = relationship("Regional", backref="usuarios")


# Modelos auxiliares para leer los nombres de las tablas
class Rol(Base):
    __tablename__ = 'roles'
    idRol = Column(Integer, primary_key=True)
    nombreRol = Column(String(50))

class Centro(Base):
    __tablename__ = 'centros'
    idCentro = Column(Integer, primary_key=True)
    nombreCentro = Column(String(100))

class Regional(Base):
    __tablename__ = 'regionales'
    idRegional = Column(Integer, primary_key=True)
    nombreRegional = Column(String(100))