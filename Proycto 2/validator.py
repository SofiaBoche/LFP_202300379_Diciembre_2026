from models import ModeloAgentes, ErrorAnalisis


def validar_modelo(modelo: ModeloAgentes) -> list[ErrorAnalisis]:
    errores: list[ErrorAnalisis] = []

    orgs: dict[str, object] = {}
    for org in modelo.organizaciones:
        if org.id in orgs:
            errores.append(
                ErrorAnalisis(
                    "Consistencia",
                    org.id,
                    f"El identificador de organización '{org.id}' está duplicado.",
                    org.fila,
                    org.columna,
                )
            )
        else:
            orgs[org.id] = org

    agentes: dict[str, object] = {}
    for ag in modelo.agentes:
        if ag.id in agentes:
            errores.append(
                ErrorAnalisis(
                    "Consistencia",
                    ag.id,
                    f"El identificador de agente '{ag.id}' está duplicado.",
                    ag.fila,
                    ag.columna,
                )
            )
        else:
            agentes[ag.id] = ag

        if ag.organizacion not in orgs:
            errores.append(
                ErrorAnalisis(
                    "Consistencia",
                    ag.organizacion,
                    f"El agente '{ag.id}' referencia una organización no declarada: '{ag.organizacion}'.",
                    ag.fila,
                    ag.columna,
                )
            )

    supervisor_de: dict[str, str] = {}
    for rel in modelo.relaciones:
        if rel.origen not in agentes:
            errores.append(
                ErrorAnalisis(
                    "Consistencia",
                    rel.origen,
                    f"Relación {rel.tipo}: el agente origen '{rel.origen}' no existe.",
                    rel.fila,
                    rel.columna,
                )
            )
        if rel.destino not in agentes:
            errores.append(
                ErrorAnalisis(
                    "Consistencia",
                    rel.destino,
                    f"Relación {rel.tipo}: el agente destino '{rel.destino}' no existe.",
                    rel.fila,
                    rel.columna,
                )
            )

        if rel.origen == rel.destino:
            errores.append(
                ErrorAnalisis(
                    "Consistencia",
                    rel.origen,
                    f"Relación {rel.tipo}: el agente '{rel.origen}' no puede apuntar a sí mismo.",
                    rel.fila,
                    rel.columna,
                )
            )
            continue

        if rel.tipo == "SUPERVISA" and rel.origen in agentes and rel.destino in agentes:
            if rel.destino in supervisor_de:
                errores.append(
                    ErrorAnalisis(
                        "Consistencia",
                        rel.destino,
                        f"El agente '{rel.destino}' ya tiene un supervisor directo ('{supervisor_de[rel.destino]}').",
                        rel.fila,
                        rel.columna,
                    )
                )
            else:
                supervisor_de[rel.destino] = rel.origen

    ciclos_reportados = set()
    for ag_id in supervisor_de:
        visitados = set()
        actual = ag_id
        while actual in supervisor_de:
            if actual in visitados:
                clave = tuple(sorted(visitados))
                if clave not in ciclos_reportados:
                    ciclos_reportados.add(clave)
                    ag = agentes[actual]
                    errores.append(
                        ErrorAnalisis(
                            "Consistencia",
                            actual,
                            f"Se detectó un ciclo en la jerarquía de supervisión que involucra a '{actual}'.",
                            ag.fila,
                            ag.columna,
                        )
                    )
                break
            visitados.add(actual)
            actual = supervisor_de[actual]

    tareas_ids = set()
    for t in modelo.tareas:
        if t.id in tareas_ids:
            errores.append(
                ErrorAnalisis(
                    "Consistencia",
                    t.id,
                    f"El identificador de tarea '{t.id}' está duplicado.",
                    t.fila,
                    t.columna,
                )
            )
        else:
            tareas_ids.add(t.id)

        if t.asignada_a not in agentes:
            errores.append(
                ErrorAnalisis(
                    "Consistencia",
                    t.asignada_a,
                    f"La tarea '{t.id}' está asignada a un agente no declarado: '{t.asignada_a}'.",
                    t.fila,
                    t.columna,
                )
            )

    return errores