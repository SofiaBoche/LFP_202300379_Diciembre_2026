from models import (
    Token,
    ErrorAnalisis,
    Organizacion,
    Agente,
    Relacion,
    Tarea,
    ModeloAgentes,
)

INICIOS_BLOQUE = {"ORGANIZACION", "AGENTE", "SUPERVISA", "COMUNICA", "TAREA", "EOF"}


class AnalizadorSintactico:
    def __init__(self, tokens: list[Token]):
        self.tokens = tokens
        self.pos = 0
        self.errores: list[ErrorAnalisis] = []
        self.organizaciones: list[Organizacion] = []
        self.agentes: list[Agente] = []
        self.relaciones: list[Relacion] = []
        self.tareas: list[Tarea] = []

    def _actual(self) -> Token:
        if self.pos < len(self.tokens):
            return self.tokens[self.pos]
        return self.tokens[-1]

    def _avanzar(self) -> Token:
        tok = self._actual()
        if self.pos < len(self.tokens) - 1:
            self.pos += 1
        return tok

    def _error(self, mensaje: str, tok: Token | None = None):
        t = tok if tok else self._actual()
        lex = t.lexema if t.lexema else "EOF"
        self.errores.append(ErrorAnalisis("Sintáctico", lex, mensaje, t.fila, t.columna))

    def _esperar(self, tipo: str, descripcion: str) -> Token | None:
        tok = self._actual()
        if tok.tipo == tipo:
            return self._avanzar()
        self._error(f"Se esperaba {descripcion}, se encontró '{tok.lexema or 'EOF'}'.", tok)
        return None

    def _esperar_campo(self, nombre_campo: str, tipo_valor: str) -> str | None:
        tok = self._actual()
        if tok.tipo == "ID" and tok.lexema == nombre_campo:
            self._avanzar()
        else:
            self._error(
                f"Se esperaba el atributo '{nombre_campo}', se encontró '{tok.lexema or 'EOF'}'.",
                tok,
            )
            self._sincronizar_hasta({";", "}"})
            if self._actual().tipo == "PUNTO_COMA":
                self._avanzar()
            return None

        self._esperar("DOS_PUNTOS", "':'")
        val_tok = self._esperar(tipo_valor, f"un valor de tipo {tipo_valor}")
        valor = None
        if val_tok:
            valor = val_tok.lexema[1:-1] if tipo_valor == "CADENA" else val_tok.lexema
        self._esperar("PUNTO_COMA", "';'")
        return valor

    def _sincronizar_hasta(self, lexemas_corte: set[str]):
        while self._actual().tipo != "EOF":
            if self._actual().lexema in lexemas_corte or self._actual().tipo in INICIOS_BLOQUE:
                break
            self._avanzar()

    def analizar(self) -> tuple[ModeloAgentes, list[ErrorAnalisis]]:

        while self._actual().tipo == "ORGANIZACION":
            self._parse_organizacion()

        while self._actual().tipo == "AGENTE":
            self._parse_agente()

        while self._actual().tipo in ("SUPERVISA", "COMUNICA"):
            self._parse_relacion()

        while self._actual().tipo == "TAREA":
            self._parse_tarea()

        while self._actual().tipo != "EOF":
            tok = self._actual()
            self._error(
                f"Declaración fuera de orden o token inesperado '{tok.lexema}'. "
                "El orden obligatorio es: ORGANIZACION -> AGENTE -> SUPERVISA/COMUNICA -> TAREA.",
                tok,
            )
            self._avanzar()

        modelo = ModeloAgentes(
            organizaciones=self.organizaciones,
            agentes=self.agentes,
            relaciones=self.relaciones,
            tareas=self.tareas,
        )
        return modelo, self.errores

    def _parse_organizacion(self):
        ini = self._avanzar()
        id_tok = self._esperar("ID", "un identificador de organización")
        self._esperar("LLAVE_ABRE", "'{'")
        nombre = self._esperar_campo("nombre", "CADENA")
        self._esperar("LLAVE_CIERRA", "'}'")

        if id_tok and nombre is not None:
            self.organizaciones.append(
                Organizacion(id=id_tok.lexema, nombre=nombre, fila=ini.fila, columna=ini.columna)
            )

    def _parse_agente(self):
        ini = self._avanzar() 
        id_tok = self._esperar("ID", "un identificador de agente")
        self._esperar("LLAVE_ABRE", "'{'")
        nombre = self._esperar_campo("nombre", "CADENA")
        rol = self._esperar_campo("rol", "CADENA")
        objetivo = self._esperar_campo("objetivo", "CADENA")
        organizacion = self._esperar_campo("organizacion", "ID")
        self._esperar("LLAVE_CIERRA", "'}'")

        if id_tok and None not in (nombre, rol, objetivo, organizacion):
            self.agentes.append(
                Agente(
                    id=id_tok.lexema,
                    nombre=nombre,
                    rol=rol,
                    objetivo=objetivo,
                    organizacion=organizacion,
                    fila=ini.fila,
                    columna=ini.columna,
                )
            )

    def _parse_relacion(self):
        tipo_tok = self._avanzar() 
        origen_tok = self._esperar("ID", "identificador del agente origen")
        self._esperar("FLECHA", "'->'")
        destino_tok = self._esperar("ID", "identificador del agente destino")
        self._esperar("PUNTO_COMA", "';'")

        if origen_tok and destino_tok:
            self.relaciones.append(
                Relacion(
                    tipo=tipo_tok.tipo,
                    origen=origen_tok.lexema,
                    destino=destino_tok.lexema,
                    fila=tipo_tok.fila,
                    columna=tipo_tok.columna,
                )
            )

    def _parse_tarea(self):
        ini = self._avanzar()  
        id_tok = self._esperar("ID", "un identificador de tarea")
        self._esperar("LLAVE_ABRE", "'{'")
        descripcion = self._esperar_campo("descripcion", "CADENA")
        asignada_a = self._esperar_campo("asignada_a", "ID")
        self._esperar("LLAVE_CIERRA", "'}'")

        if id_tok and descripcion is not None and asignada_a is not None:
            self.tareas.append(
                Tarea(
                    id=id_tok.lexema,
                    descripcion=descripcion,
                    asignada_a=asignada_a,
                    fila=ini.fila,
                    columna=ini.columna,
                )
            )