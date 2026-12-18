import math
from dataclasses import dataclass, field
from typing import Any, Dict, List, Optional, Tuple
from lexer import Token, ErrorReporte


OPERACIONES_BINARIAS = {
    "SUMA",
    "RESTA",
    "MULTIPLICACION",
    "DIVISION",
    "POTENCIA",
    "RAIZ",
    "MOD",
}

OPERACIONES_UNARIAS = {
    "INVERSO",
    "SENO",
    "COSENO",
    "TANGENTE",
}

TODAS_OPERACIONES = OPERACIONES_BINARIAS | OPERACIONES_UNARIAS


@dataclass
class NodoArbol:
    etiqueta: str
    valor: Optional[float] = None
    es_hoja: bool = False
    hijos: List["NodoArbol"] = field(default_factory=list)


@dataclass
class ResultadoOperacion:
    numero: int
    operacion: str
    operandos_texto: str
    resultado: Optional[float]
    estado: str
    arbol: Optional[NodoArbol] = None


class ParserEvaluadorLSON:
    """Validador sintáctico/estructural y evaluador aritmético para LSON."""

    def __init__(self, tokens: List[Token], errores_previos: List[ErrorReporte]):
        self.tokens = tokens
        self.pos = 0
        self.errores: List[ErrorReporte] = list(errores_previos)
        self.resultados: List[ResultadoOperacion] = []
        self.estilos: Dict[str, str] = {
            "Texto": "Resultado de operaciones",
            "Color-Fondo-Nodo": "Amarillo",
            "Color-Fuente-Nodo": "Rojo",
            "Forma-Nodo": "Circulo",
        }

    def _actual(self) -> Optional[Token]:
        if self.pos < len(self.tokens):
            return self.tokens[self.pos]
        return None

    def _avanzar(self) -> Optional[Token]:
        tok = self._actual()
        if tok is not None:
            self.pos += 1
        return tok

    def _registrar_error(
        self, categoria: str, lexema: str, descripcion: str, fila: int, col: int
    ):
        self.errores.append(
            ErrorReporte(
                numero=len(self.errores) + 1,
                categoria=categoria,
                lexema=lexema,
                descripcion=descripcion,
                fila=fila,
                columna=col,
            )
        )

    def _quitar_comillas(self, cadena: str) -> str:
        if len(cadena) >= 2 and cadena[0] == '"' and cadena[-1] == '"':
            return cadena[1:-1]
        return cadena

    def _esperar(self, tipo: str, descripcion_error: str) -> Optional[Token]:
        tok = self._actual()
        if tok is not None and tok.tipo == tipo:
            return self._avanzar()
        if tok is not None:
            self._registrar_error(
                "Estructura",
                tok.lexema,
                f"{descripcion_error} (se encontró '{tok.lexema}').",
                tok.fila,
                tok.columna,
            )
        else:
            self._registrar_error(
                "Estructura",
                "EOF",
                f"{descripcion_error} (fin de archivo inesperado).",
                1,
                1,
            )
        return None

    def _parsear_valor(self) -> Tuple[Any, Optional[Token]]:
        tok = self._actual()
        if tok is None:
            self._registrar_error(
                "Estructura", "EOF", "Se esperaba un valor.", 1, 1
            )
            return None, None

        if tok.tipo == "CADENA":
            self._avanzar()
            return self._quitar_comillas(tok.lexema), tok

        if tok.tipo in ("ENTERO", "DECIMAL"):
            self._avanzar()
            return float(tok.lexema), tok

        if tok.tipo == "LLAVE_ABRE":
            return self._parsear_objeto(), tok

        if tok.tipo == "CORCHETE_ABRE":
            return self._parsear_lista(), tok

        self._registrar_error(
            "Estructura",
            tok.lexema,
            f"Valor no válido: '{tok.lexema}'.",
            tok.fila,
            tok.columna,
        )
        self._avanzar()
        return None, tok

    def _parsear_objeto(self) -> Dict[str, Tuple[Any, Token]]:
        obj: Dict[str, Tuple[Any, Token]] = {}
        tok_abre = self._esperar("LLAVE_ABRE", "Se esperaba '{' para iniciar un objeto")
        if tok_abre is None:
            return obj

        while self._actual() is not None and self._actual().tipo != "LLAVE_CIERRA":
            tok_clave = self._actual()
            if tok_clave.tipo != "CADENA":
                self._registrar_error(
                    "Estructura",
                    tok_clave.lexema,
                    f"Se esperaba una clave de texto entre comillas, se encontró '{tok_clave.lexema}'.",
                    tok_clave.fila,
                    tok_clave.columna,
                )
                self._avanzar()
                if self._actual() and self._actual().tipo == "PUNTO_Y_COMA":
                    self._avanzar()
                continue

            self._avanzar()
            clave = self._quitar_comillas(tok_clave.lexema)

            if self._esperar("DOS_PUNTOS", f"Se esperaba ':' después de la clave '{clave}'") is None:
                continue

            valor, tok_valor = self._parsear_valor()
            if clave in obj:
                self._registrar_error(
                    "Estructura",
                    tok_clave.lexema,
                    f"Clave duplicada '{clave}' en el mismo objeto.",
                    tok_clave.fila,
                    tok_clave.columna,
                )
            obj[clave] = (valor, tok_valor if tok_valor else tok_clave)

            if self._actual() is not None:
                if self._actual().tipo == "PUNTO_Y_COMA":
                    self._avanzar()
                elif self._actual().tipo != "LLAVE_CIERRA":
                    t = self._actual()
                    self._registrar_error(
                        "Estructura",
                        t.lexema,
                        "Se esperaba ';' entre pares clave-valor o '}' para cerrar el objeto.",
                        t.fila,
                        t.columna,
                    )

        self._esperar("LLAVE_CIERRA", "Se esperaba '}' para cerrar el objeto")
        return obj

    def _parsear_lista(self) -> List[Tuple[Any, Token]]:
        lista: List[Tuple[Any, Token]] = []
        tok_abre = self._esperar(
            "CORCHETE_ABRE", "Se esperaba '[' para iniciar una lista"
        )
        if tok_abre is None:
            return lista

        while self._actual() is not None and self._actual().tipo != "CORCHETE_CIERRA":
            val, tok_val = self._parsear_valor()
            if tok_val is not None:
                lista.append((val, tok_val))

            if self._actual() is not None:
                if self._actual().tipo == "PUNTO_Y_COMA":
                    self._avanzar()
                elif self._actual().tipo != "CORCHETE_CIERRA":
                    t = self._actual()
                    self._registrar_error(
                        "Estructura",
                        t.lexema,
                        "Se esperaba ';' entre elementos de la lista o ']' para cerrarla.",
                        t.fila,
                        t.columna,
                    )

        self._esperar("CORCHETE_CIERRA", "Se esperaba ']' para cerrar la lista")
        return lista

    @staticmethod
    def _formatear_num(val: float) -> str:
        if val == int(val):
            return str(int(val))
        return f"{val:.4f}".rstrip("0").rstrip(".")

    def _evaluar_operacion(
        self, obj: Dict[str, Tuple[Any, Token]], tok_obj: Token
    ) -> Tuple[Optional[float], Optional[NodoArbol], str, str]:
        """Devuelve (resultado, nodo_arbol, nombre_op, texto_operandos)."""
        if "Operacion" not in obj:
            self._registrar_error(
                "Estructura",
                tok_obj.lexema,
                "Falta la clave obligatoria 'Operacion' en el objeto.",
                tok_obj.fila,
                tok_obj.columna,
            )
            return None, None, "DESCONOCIDA", "—"

        op_val, tok_op = obj["Operacion"]
        if not isinstance(op_val, str):
            self._registrar_error(
                "Estructura",
                str(op_val),
                "El valor de 'Operacion' debe ser una cadena de texto.",
                tok_op.fila,
                tok_op.columna,
            )
            return None, None, "INVALIDA", "—"

        nombre_op = op_val.upper()
        if nombre_op not in TODAS_OPERACIONES:
            self._registrar_error(
                "Estructura",
                op_val,
                f"Operación '{op_val}' no reconocida en LSON.",
                tok_op.fila,
                tok_op.columna,
            )
            return None, None, op_val, "—"

        es_binaria = nombre_op in OPERACIONES_BINARIAS

        if "Valor1" not in obj:
            self._registrar_error(
                "Estructura",
                nombre_op,
                f"La operación '{nombre_op}' requiere 'Valor1'.",
                tok_op.fila,
                tok_op.columna,
            )
            return None, None, nombre_op, "Falta Valor1"

        if es_binaria and "Valor2" not in obj:
            self._registrar_error(
                "Estructura",
                nombre_op,
                f"La operación binaria '{nombre_op}' requiere exactamente 'Valor1' y 'Valor2'.",
                tok_op.fila,
                tok_op.columna,
            )
            return None, None, nombre_op, "Falta Valor2"

        if not es_binaria and "Valor2" in obj:
            _, tok_v2 = obj["Valor2"]
            self._registrar_error(
                "Estructura",
                "Valor2",
                f"La operación unaria '{nombre_op}' solo admite 'Valor1' (no 'Valor2').",
                tok_v2.fila,
                tok_v2.columna,
            )
            return None, None, nombre_op, "Sobran operandos"
        
        v1_raw, tok_v1 = obj["Valor1"]
        if isinstance(v1_raw, dict):
            v1, nodo1, sub_op1, _ = self._evaluar_operacion(v1_raw, tok_v1)
            txt_v1 = f"{sub_op1}(...)" if v1 is None else f"{sub_op1}={self._formatear_num(v1)}"
        elif isinstance(v1_raw, (int, float)):
            v1 = float(v1_raw)
            nodo1 = NodoArbol(etiqueta=self._formatear_num(v1), valor=v1, es_hoja=True)
            txt_v1 = self._formatear_num(v1)
        else:
            self._registrar_error(
                "Estructura",
                str(v1_raw),
                f"'Valor1' en '{nombre_op}' debe ser un número o una operación anidada.",
                tok_v1.fila,
                tok_v1.columna,
            )
            return None, None, nombre_op, "Valor1 inválido"

        if v1 is None:
            return None, None, nombre_op, f"{txt_v1}"

        if not es_binaria:
            txt_ops = f"Valor1={txt_v1}"
            res = None
            try:
                if nombre_op == "INVERSO":
                    if v1 == 0:
                        self._registrar_error(
                            "Matemático",
                            nombre_op,
                            "Error en INVERSO: no se puede calcular 1/0.",
                            tok_op.fila,
                            tok_op.columna,
                        )
                        return None, None, nombre_op, txt_ops
                    res = 1.0 / v1
                elif nombre_op == "SENO":
                    res = math.sin(math.radians(v1))
                elif nombre_op == "COSENO":
                    res = math.cos(math.radians(v1))
                elif nombre_op == "TANGENTE":
               
                    resto = (v1 - 90.0) % 180.0
                    if math.isclose(resto, 0.0, abs_tol=1e-9) or math.isclose(
                        resto, 180.0, abs_tol=1e-9
                    ):
                        self._registrar_error(
                            "Matemático",
                            nombre_op,
                            f"TANGENTE indefinida en {self._formatear_num(v1)}° (90 + 180k).",
                            tok_op.fila,
                            tok_op.columna,
                        )
                        return None, None, nombre_op, txt_ops
                    res = math.tan(math.radians(v1))
            except OverflowError:
                self._registrar_error(
                    "Matemático",
                    nombre_op,
                    f"Desbordamiento numérico al calcular '{nombre_op}'.",
                    tok_op.fila,
                    tok_op.columna,
                )
                return None, None, nombre_op, txt_ops

            nodo = NodoArbol(
                etiqueta=f"{nombre_op}\n{self._formatear_num(res)}",
                valor=res,
                es_hoja=False,
                hijos=[nodo1],
            )
            return res, nodo, nombre_op, txt_ops

        v2_raw, tok_v2 = obj["Valor2"]
        if isinstance(v2_raw, dict):
            v2, nodo2, sub_op2, _ = self._evaluar_operacion(v2_raw, tok_v2)
            txt_v2 = f"{sub_op2}(...)" if v2 is None else f"{sub_op2}={self._formatear_num(v2)}"
        elif isinstance(v2_raw, (int, float)):
            v2 = float(v2_raw)
            nodo2 = NodoArbol(etiqueta=self._formatear_num(v2), valor=v2, es_hoja=True)
            txt_v2 = self._formatear_num(v2)
        else:
            self._registrar_error(
                "Estructura",
                str(v2_raw),
                f"'Valor2' en '{nombre_op}' debe ser un número o una operación anidada.",
                tok_v2.fila,
                tok_v2.columna,
            )
            return None, None, nombre_op, f"Valor1={txt_v1}, Valor2 inválido"

        txt_ops = f"Valor1={txt_v1}, Valor2={txt_v2}"
        if v2 is None:
            return None, None, nombre_op, txt_ops

        res = None
        try:
            if nombre_op == "SUMA":
                res = v1 + v2
            elif nombre_op == "RESTA":
                res = v1 - v2
            elif nombre_op == "MULTIPLICACION":
                res = v1 * v2
            elif nombre_op == "DIVISION":
                if v2 == 0:
                    self._registrar_error(
                        "Matemático",
                        nombre_op,
                        "División entre cero no permitida.",
                        tok_op.fila,
                        tok_op.columna,
                    )
                    return None, None, nombre_op, txt_ops
                res = v1 / v2
            elif nombre_op == "MOD":
                if v2 == 0:
                    self._registrar_error(
                        "Matemático",
                        nombre_op,
                        "Módulo entre cero no permitido.",
                        tok_op.fila,
                        tok_op.columna,
                    )
                    return None, None, nombre_op, txt_ops
                res = v1 % v2
            elif nombre_op == "POTENCIA":
                res = math.pow(v1, v2)
            elif nombre_op == "RAIZ":
                if v2 <= 0 or not math.isclose(v2, round(v2), abs_tol=1e-9):
                    self._registrar_error(
                        "Matemático",
                        nombre_op,
                        f"RAIZ requiere que Valor2 sea un entero positivo (recibido: {self._formatear_num(v2)}).",
                        tok_op.fila,
                        tok_op.columna,
                    )
                    return None, None, nombre_op, txt_ops
                indice = int(round(v2))
                if v1 < 0 and indice % 2 == 0:
                    self._registrar_error(
                        "Matemático",
                        nombre_op,
                        f"No existe raíz real de índice par ({indice}) para un radicando negativo ({self._formatear_num(v1)}).",
                        tok_op.fila,
                        tok_op.columna,
                    )
                    return None, None, nombre_op, txt_ops
                if v1 < 0 and indice % 2 == 1:
                    res = -math.pow(abs(v1), 1.0 / indice)
                else:
                    res = math.pow(v1, 1.0 / indice)
        except (OverflowError, ValueError) as exc:
            self._registrar_error(
                "Matemático",
                nombre_op,
                f"Error matemático en '{nombre_op}': {exc}",
                tok_op.fila,
                tok_op.columna,
            )
            return None, None, nombre_op, txt_ops

        nodo = NodoArbol(
            etiqueta=f"{nombre_op}\n{self._formatear_num(res)}",
            valor=res,
            es_hoja=False,
            hijos=[nodo1, nodo2],
        )
        return res, nodo, nombre_op, txt_ops

    def ejecutar(self):
        if not self.tokens:
            return self.resultados, self.errores, self.estilos

        raiz = self._parsear_objeto()

        if self._actual() is not None:
            t = self._actual()
            self._registrar_error(
                "Estructura",
                t.lexema,
                f"Contenido inesperado después del cierre del objeto raíz: '{t.lexema}'.",
                t.fila,
                t.columna,
            )

        for clave_estilo in self.estilos:
            if clave_estilo in raiz:
                val, _ = raiz[clave_estilo]
                if isinstance(val, str):
                    self.estilos[clave_estilo] = val

        if "Operaciones" not in raiz:
            self._registrar_error(
                "Estructura",
                "Operaciones",
                "Falta la clave obligatoria 'Operaciones' en el objeto raíz.",
                1,
                1,
            )
            return self.resultados, self.errores, self.estilos

        ops_val, tok_ops = raiz["Operaciones"]
        if not isinstance(ops_val, list):
            self._registrar_error(
                "Estructura",
                str(ops_val),
                "El valor de 'Operaciones' debe ser una lista entre [].",
                tok_ops.fila,
                tok_ops.columna,
            )
            return self.resultados, self.errores, self.estilos

        for item, tok_item in ops_val:
            if not isinstance(item, dict):
                self._registrar_error(
                    "Estructura",
                    str(item),
                    "Cada elemento de 'Operaciones' debe ser un objeto entre {}.",
                    tok_item.fila,
                    tok_item.columna,
                )
                continue

            res, arbol, nombre_op, txt_ops = self._evaluar_operacion(item, tok_item)
            self.resultados.append(
                ResultadoOperacion(
                    numero=len(self.resultados) + 1,
                    operacion=nombre_op,
                    operandos_texto=txt_ops,
                    resultado=res,
                    estado="Correcta" if res is not None else "Error",
                    arbol=arbol,
                )
            )

        return self.resultados, self.errores, self.estilos