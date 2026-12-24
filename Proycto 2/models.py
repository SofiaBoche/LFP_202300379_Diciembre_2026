from dataclasses import dataclass
from typing import Optional


@dataclass
class Token:
    tipo: str
    lexema: str
    fila: int
    columna: int


@dataclass
class ErrorAnalisis:
    categoria: str   
    lexema: str
    descripcion: str
    fila: int
    columna: int


@dataclass
class Organizacion:
    id: str
    nombre: str
    fila: int
    columna: int


@dataclass
class Agente:
    id: str
    nombre: str
    rol: str
    objetivo: str
    organizacion: str
    fila: int
    columna: int


@dataclass
class Relacion:
    tipo: str      
    origen: str
    destino: str
    fila: int
    columna: int


@dataclass
class Tarea:
    id: str
    descripcion: str
    asignada_a: str
    fila: int
    columna: int


@dataclass
class ModeloAgentes:
    organizaciones: list[Organizacion]
    agentes: list[Agente]
    relaciones: list[Relacion]
    tareas: list[Tarea]