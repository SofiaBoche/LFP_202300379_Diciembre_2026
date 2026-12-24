from models import Token, ErrorAnalisis

PALABRAS_RESERVADAS = {
    "ORGANIZACION",
    "AGENTE",
    "SUPERVISA",
    "COMUNICA",
    "TAREA",
}


class AnalizadorLexico:
    def __init__(self, texto: str):
        self.texto = texto
        self.longitud = len(texto)
        self.pos = 0
        self.fila = 1
        self.columna = 1
        self.tokens: list[Token] = []
        self.errores: list[ErrorAnalisis] = []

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

    def analizar(self) -> tuple[list[Token], list[ErrorAnalisis]]:
        while self.pos < self.longitud:
            ch = self._actual()

            if ch in (" ", "\t", "\r", "\n"):
                self._avanzar()
                continue

            fila_ini = self.fila
            col_ini = self.columna

            if ch == "{":
                self.tokens.append(Token("LLAVE_ABRE", "{", fila_ini, col_ini))
                self._avanzar()
                continue
            if ch == "}":
                self.tokens.append(Token("LLAVE_CIERRA", "}", fila_ini, col_ini))
                self._avanzar()
                continue
            if ch == ":":
                self.tokens.append(Token("DOS_PUNTOS", ":", fila_ini, col_ini))
                self._avanzar()
                continue
            if ch == ";":
                self.tokens.append(Token("PUNTO_COMA", ";", fila_ini, col_ini))
                self._avanzar()
                continue

            if ch == "-":
                if self._siguiente() == ">":
                    self._avanzar()
                    self._avanzar()
                    self.tokens.append(Token("FLECHA", "->", fila_ini, col_ini))
                else:
                    self._avanzar()
                    self.errores.append(
                        ErrorAnalisis(
                            "Léxico",
                            "-",
                            "Símbolo inválido; se esperaba '->'.",
                            fila_ini,
                            col_ini,
                        )
                    )
                continue

            if ch == '"':
                self._leer_cadena(fila_ini, col_ini)
                continue

            if ch.isalpha() or ch == "_":
                self._leer_identificador(fila_ini, col_ini)
                continue

            self._avanzar()
            self.errores.append(
                ErrorAnalisis(
                    "Léxico",
                    ch,
                    f"Carácter no reconocido '{ch}'.",
                    fila_ini,
                    col_ini,
                )
            )

        self.tokens.append(Token("EOF", "", self.fila, self.columna))
        return self.tokens, self.errores

    def _leer_identificador(self, fila_ini: int, col_ini: int):
        lexema = ""
        while self.pos < self.longitud:
            ch = self._actual()
            if ch.isalnum() or ch == "_":
                lexema += self._avanzar()
            else:
                break

        if lexema in PALABRAS_RESERVADAS:
            self.tokens.append(Token(lexema, lexema, fila_ini, col_ini))
        else:
            self.tokens.append(Token("ID", lexema, fila_ini, col_ini))

    def _leer_cadena(self, fila_ini: int, col_ini: int):
        lexema = self._avanzar()
        cerrada = False

        while self.pos < self.longitud:
            ch = self._actual()
            if ch == "\n" or ch == "\r":
                break
            lexema += self._avanzar()
            if ch == '"':
                cerrada = True
                break

        if cerrada:
            self.tokens.append(Token("CADENA", lexema, fila_ini, col_ini))
        else:
            self.errores.append(
                ErrorAnalisis(
                    "Léxico",
                    lexema,
                    "Cadena sin cerrar (no se permiten saltos de línea dentro de comillas).",
                    fila_ini,
                    col_ini,
                )
            )