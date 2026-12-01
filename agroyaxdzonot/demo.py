"""Datos de ejemplo (opcional) para probar la aplicación.

Uso:  python run.py --demo     (crea ~12 animales con genealogía completa,
                               montas, gestaciones, partos, pesos y sanidad)

Los datos se agregan a la base de datos local; si ya existe el arete se omite.
"""
from __future__ import annotations

from datetime import date, timedelta

from agroyaxdzonot.core import repos
from agroyaxdzonot.db import bd as bd_activa


def _hoy_menos(dias: int) -> str:
    return (date.today() - timedelta(days=dias)).isoformat()


def crear_datos_demo(base=None) -> str:
    d = base if base is not None else bd_activa()

    def crear(**kw):
        if kw.get("arete") and d.uno("SELECT id FROM animales WHERE arete=?", (kw["arete"],)):
            return d.uno("SELECT id FROM animales WHERE arete=?", (kw["arete"],))["id"]
        return repos.crear_animal(kw, d)

    repos.crear_potrero(dict(nombre="Potrero Norte", superficie_ha=45.0,
                             tipo="Potrero de pastoreo", notas="Cucha de agua"), d)
    repos.crear_potrero(dict(nombre="Potrero Sur", superficie_ha=30.5,
                             tipo="Potrero de pastoreo"), d)
    repos.crear_potrero(dict(nombre="Corral de trabajo", superficie_ha=1.2,
                             tipo="Corral"), d)
    repos.crear_lote(dict(nombre="Vacas de cría", descripcion="Hembras en producción"), d)
    repos.crear_lote(dict(nombre="Becerros", descripcion="Crías al pie"), d)
    repos.crear_lote(dict(nombre="Toros", descripcion="Sementales en servicio"), d)

    # Generación 1: bisabuelos y abuelos
    t0 = crear(arete="T-000", nombre="Patriarca", especie_id=1, sexo="M", raza="Brahman",
               fecha_nacimiento=_hoy_menos(3600), origen="Comprado",
               procedencia="Rancho El Caracol", lote_id=3)
    v0 = crear(arete="V-000", nombre="Brisa", especie_id=1, sexo="H", raza="Brahman",
               fecha_nacimiento=_hoy_menos(3500), origen="Comprado",
               procedencia="Rancho La Huerta", lote_id=1)
    s1 = crear(arete="T-001", nombre="Fundador", especie_id=1, sexo="M", raza="Brahman",
               fecha_nacimiento=_hoy_menos(3000), origen="Comprado",
               procedencia="Rancho El Caracol", lote_id=3,
               padre_id=t0)
    d1 = crear(arete="V-001", nombre="Noche", especie_id=1, sexo="H", raza="Brahman",
               fecha_nacimiento=_hoy_menos(3100), origen="Comprado",
               procedencia="Rancho La Huerta", lote_id=1,
               madre_id=v0)
    s2 = crear(arete="T-002", nombre="Centenario", especie_id=1, sexo="M",
               raza="Simental", fecha_nacimiento=_hoy_menos(2900), origen="Comprado",
               lote_id=3)
    d2 = crear(arete="V-002", nombre="Perla", especie_id=1, sexo="H", raza="Simental",
               fecha_nacimiento=_hoy_menos(2850), lote_id=1)
    # Generación 2: semental comprado (sin parentesco con las vacas) y vientres con genealogía
    toro = crear(arete="T-010", nombre="Duque", especie_id=1, sexo="M", raza="Brahman",
                 fecha_nacimiento=_hoy_menos(1900), origen="Comprado",
                 procedencia="Rancho Los Cedros", lote_id=3,
                 potrero_id=1, caracteristicas="Manchas blancas en el lomo")
    vaca1 = crear(arete="V-010", nombre="Estrella", especie_id=1, sexo="H", raza="Brahman",
                  fecha_nacimiento=_hoy_menos(1800), madre_id=d1, padre_id=s1, lote_id=1,
                  potrero_id=1)
    vaca2 = crear(arete="V-011", nombre="Luna", especie_id=1, sexo="H", raza="F1 Brahman-Simental",
                  fecha_nacimiento=_hoy_menos(1500), madre_id=d2, padre_id=s2, lote_id=1,
                  potrero_id=1)
    vaca3 = crear(arete="V-012", nombre="Aurora", especie_id=1, sexo="H", raza="Simental",
                  fecha_nacimiento=_hoy_menos(1300), madre_id=d2, padre_id=s2, lote_id=1,
                  potrero_id=2)
    # Generación 3: becerros con partos completos
    m1 = repos.crear_monta(dict(hembra_id=vaca1, semental_id=toro,
                                fecha_monta=_hoy_menos(500), tipo="Monta natural",
                                notas="Servicio de primavera"), d)
    repos.crear_diagnostico(dict(monta_id=m1, fecha=_hoy_menos(455),
                                 resultado="Positiva", metodo="Palpación rectal"), d)
    repos.crear_parto(dict(hembra_id=vaca1, monta_id=m1, semental_id=toro,
                           fecha_parto=_hoy_menos(217), tipo_parto="Normal"),
                      [dict(arete="B-100", nombre="Rayo", sexo="M", peso_nacimiento=34.0,
                            estado="Viva", registrar=True)], d)
    m2 = repos.crear_monta(dict(hembra_id=vaca2, semental_id=toro,
                                fecha_monta=_hoy_menos(460), tipo="Monta natural"), d)
    repos.crear_diagnostico(dict(monta_id=m2, fecha=_hoy_menos(415), resultado="Positiva",
                                 metodo="Ecografía"), d)
    repos.crear_parto(dict(hembra_id=vaca2, monta_id=m2, semental_id=toro,
                           fecha_parto=_hoy_menos(177), tipo_parto="Asistido",
                           notas="Requirió ayuda del capataz"),
                      [dict(arete="B-101", nombre="Nube", sexo="H", peso_nacimiento=31.5,
                            estado="Viva", registrar=True)], d)
    # Gestación activa de Aurora con semental externo (IA)
    m3 = repos.crear_monta(dict(hembra_id=vaca3, semental_externo="Saztec (IA comercial)",
                                fecha_monta=_hoy_menos(120), tipo="Inseminación artificial",
                                raza_semen="Angus", pajilla="Lote A-2026",
                                inseminador="Dr. Ramírez"), d)
    repos.crear_diagnostico(dict(monta_id=m3, fecha=_hoy_menos(75), resultado="Positiva",
                                 metodo="Palpación rectal", dias_gestacion=45), d)
    # Pesos y GPD
    for arete, base in (("B-100", 34), ("B-101", 31.5)):
        aid = d.uno("SELECT id FROM animales WHERE arete=?", (arete,))["id"]
        repos.crear_peso(aid, _hoy_menos(180), base + 45, 2.5, bd=d)
        repos.crear_peso(aid, _hoy_menos(120), base + 100, 3.0, bd=d)
        repos.crear_peso(aid, _hoy_menos(60), base + 160, 3.5, bd=d)
    repos.crear_peso(vaca1, _hoy_menos(60), 430, 3.0, bd=d)
    # Sanidad
    for aid in (vaca1, vaca2, vaca3, toro):
        repos.crear_evento_sanidad(dict(
            animal_id=aid, fecha=_hoy_menos(200), tipo="Vacuna", concepto="Trípice bovino",
            producto="Biovac Trivalente", dosis="5 ml", via="Subcutánea",
            veterinario="Dr. Ramírez", costo=120.0, dias_retiro=21,
            fecha_proxima=_hoy_menos(-165), notas="Campaña de otoño"), d)
        repos.crear_evento_sanidad(dict(
            animal_id=aid, fecha=_hoy_menos(150), tipo="Desparasitación",
            concepto="Ivermectina 1 %", producto="Ivomec", dosis="1 ml/50 kg",
            via="Inyectable subcutánea", costo=45.0), d)
    # Compra de un novillo listo para engorda
    crear(arete="N-200", nombre="Faro", especie_id=1, sexo="M", raza="Simental",
          fecha_nacimiento=_hoy_menos(400), origen="Comprado",
          procedencia="Subasta municipal", lote_id=2, potrero_id=2,
          precio_compra=18000.0)
    n200 = d.uno("SELECT id FROM animales WHERE arete='N-200'")["id"]
    repos.crear_peso(n200, _hoy_menos(30), 310, 3.0, bd=d)
    repos.crear_peso(n200, _hoy_menos(1), 328, 3.2, bd=d)

    return "Datos de ejemplo creados."
