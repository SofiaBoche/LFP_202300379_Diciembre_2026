from dataclasses import dataclass
from typing import List


@dataclass
class Token:
    numero: int
    tipo: str
    lexema: str
    fila: int
    columna: int


@dataclass
class ErrorReporte:
    numero: int
    categoria: str   
    lexema: str
    descripcion: str
    fila: int
    columna: int


class LexerLSON:
    """Analizador léxico manual mediante AFD para el lenguaje LSON."""

    def __init__(self, texto: str):
        self.texto = texto
        self.longitud = len(texto)
        self.pos = 0
        self.fila = 1
        self.columna = 1
        self.tokens: List[Token] = []
        self.errores: List[ErrorReporte] = []

    def _actual(self) -> str:
        if self.pos < self.longitud:
            return self.texto[self.pos]
        return ""

    def _siguiente(self) -> str:
        if self.pos + 1 < self.longitud:
            return self.texto[self.pos + 1]
        return ""

    def _avanzar(self) -> str:
        ch = self._actual()
        self.pos += 1
        if ch == "\n":
            self.fila += 1
            self.columna = 1
        else:
            self.columna += 1
        return ch

    def _agregar_token(self, tipo: str, lexema: str, fila: int, col: int):
        self.tokens.append(
            Token(
                numero=len(self.tokens) + 1,
                tipo=tipo,
                lexema=lexema,
                fila=fila,
                columna=col,
            )
        )

    def _agregar_error(self, lexema: str, descripcion: str, fila: int, col: int):
        self.errores.append(
            ErrorReporte(
                numero=len(self.errores) + 1,
                categoria="Léxico",
                lexema=lexema,
                descripcion=descripcion,
                fila=fila,
                columna=col,
            )
        )

    @staticmethod
    def _es_digito(ch: str) -> bool:
        return "0" <= ch <= "9"

    def _leer_cadena(self, fila_ini: int, col_ini: int):
        lexema = self._avanzar()  
        while self.pos < self.longitud:
            ch = self._actual()
            if ch == '"':
                lexema += self._avanzar()
                self._agregar_token("CADENA", lexema, fila_ini, col_ini)
                return
            if ch == "\n":
                self._agregar_error(
                    lexema,
                    "Cadena de texto con salto de línea o sin comilla de cierre.",
                    fila_ini,
                    col_ini,
                )
                return
            lexema += self._avanzar()

        self._agregar_error(
            lexema,
            "Cadena de texto sin comilla de cierre al final del archivo.",
            fila_ini,
            col_ini,
        )

    def _leer_numero(self, fila_ini: int, col_ini: int):
        lexema = ""
        estado = "INICIO"

        if self._actual() == "-":
            lexema += self._avanzar()
            estado = "SIGNO"

        if not self._es_digito(self._actual()):
            self._agregar_error(
                lexema,
                "Número inválido: después del signo '-' se espera al menos un dígito.",
                fila_ini,
                col_ini,
            )
            return

        estado = "ENTERO"
        while self._es_digito(self._actual()):
            lexema += self._avanzar()

        if self._actual() == ".":
            lexema += self._avanzar()
            if not self._es_digito(self._actual()):
                self._agregar_error(
                    lexema,
                    "Número decimal inválido: se esperaba al menos un dígito después del punto.",
                    fila_ini,
                    col_ini,
                )
                return
            estado = "DECIMAL"
            while self._es_digito(self._actual()):
                lexema += self._avanzar()

        if self._actual() == ".":
            while self.pos < self.longitud and (
                self._es_digito(self._actual()) or self._actual() == "."
            ):
                lexema += self._avanzar()
            self._agregar_error(
                lexema,
                "Número inválido: contiene más de un punto decimal.",
                fila_ini,
                col_ini,
            )
            return

        tipo = "DECIMAL" if estado == "DECIMAL" else "ENTERO"
        self._agregar_token(tipo, lexema, fila_ini, col_ini)

    def analizar(self):
        simbolos = {
            "{": "LLAVE_ABRE",
            "}": "LLAVE_CIERRA",
            "[": "CORCHETE_ABRE",
            "]": "CORCHETE_CIERRA",
            ":": "DOS_PUNTOS",
            ";": "PUNTO_Y_COMA",
        }

        while self.pos < self.longitud:
            ch = self._actual()
            fila_ini = self.fila
            col_ini = self.columna

            if ch in (" ", "\t", "\r", "\n"):
                self._avanzar()
                continue

            if ch in simbolos:
                lexema = self._avanzar()
                self._agregar_token(simbolos[ch], lexema, fila_ini, col_ini)
                continue

            if ch == ",":
                lexema = self._avanzar()
                self._agregar_error(
                    lexema,
                    "Carácter ',' no permitido en LSON; use ';' como separador.",
                    fila_ini,
                    col_ini,
                )
                continue

            if ch == '"':
                self._leer_cadena(fila_ini, col_ini)
                continue

            if self._es_digito(ch) or ch == "-":
                self._leer_numero(fila_ini, col_ini)
                continue

            lexema = self._avanzar()
            self._agregar_error(
                lexema,
                f"Carácter desconocido o no válido en LSON: '{lexema}'.",
                fila_ini,
                col_ini,
            )

        return self.tokens, self.errores