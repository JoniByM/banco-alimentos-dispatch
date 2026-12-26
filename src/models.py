class Lote:
    def __init__(self, id_lote, kg_disponibles, dias_vencimiento):
        self.id_lote = id_lote
        self.kg_disponibles = kg_disponibles
        self.dias_vencimiento = dias_vencimiento

    def descontar(self, kg):
        entregado = min(kg, self.kg_disponibles)
        self.kg_disponibles -= entregado
        return entregado


class Comedor:
    def __init__(self, id_comedor, nombre, ciudad, distancia_km, demanda_kg, prioridad, acepta_urgente):
        self.id_comedor = id_comedor
        self.nombre = nombre
        self.ciudad = ciudad
        self.distancia_km = distancia_km
        self.demanda_kg = demanda_kg
        self.prioridad = prioridad  # 1 = Alta, 2 = Media, 3 = Baja
        self.acepta_urgente = acepta_urgente
        self.kg_recibidos = 0

    def falta_kg(self):
        return self.demanda_kg - self.kg_recibidos


class Furgon:
    def __init__(self, id_furgon, placa, capacidad_max_kg):
        self.id_furgon = id_furgon
        self.placa = placa
        self.capacidad_max_kg = capacidad_max_kg