thresholds = {
    "Viscosidad a 100°C": {"monitoreo": 90, "accion": 90},
    "Fe": {"monitoreo": 50, "accion": 100},
    "Cu": {"monitoreo": 8, "accion": 15},
    "Pb": {"monitoreo": 7, "accion": 10},
    "Al": {"monitoreo": 8, "accion": 15},
    "Sn": {"monitoreo": 3, "accion": 5},
    "Cr": {"monitoreo": 2, "accion": 4},
    "Ni": {"monitoreo": 2, "accion": 4},
    "Si": {"monitoreo": 30, "accion": 80},
    "Na": {"monitoreo": None, "accion": 2},
    "CFe": {"monitoreo": 50, "accion": 100}
}

def evaluar_parametros(datos):
    resultado_final = "NORMAL"
    for param, valor in datos.items():
        if param not in thresholds:
            continue
        th = thresholds[param]
        if th["accion"] is not None and valor >= th["accion"]:
            resultado_final = "ACCION REQUERIDA"
        elif th["monitoreo"] is not None and valor >= th["monitoreo"]:
            if resultado_final != "ACCION REQUERIDA":
                resultado_final = "MONITOREO"
    return resultado_final
def evaluar_parametro_individual(parametro, valor):
    """
    Evalúa un solo parámetro usando la misma lógica de thresholds
    que utiliza evaluar_parametros().
    Retorna: NORMAL / MONITOREO / ACCION REQUERIDA
    """

    if parametro not in thresholds:
        return "NORMAL"

    th = thresholds[parametro]

    # Evaluar ACCIÓN
    if th["accion"] is not None and valor >= th["accion"]:
        return "ACCION REQUERIDA"

    # Evaluar MONITOREO
    if th["monitoreo"] is not None and valor >= th["monitoreo"]:
        return "MONITOREO"

    return "NORMAL"
