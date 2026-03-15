"""
SVGex - Modelos de datos para genogramas.
Define las estructuras de Persona, Relación y Genograma.
"""
import uuid
import json
from dataclasses import dataclass, field, asdict
from typing import Optional
from datetime import datetime


@dataclass
class Persona:
    """Representa una persona en el genograma."""
    id: str = field(default_factory=lambda: str(uuid.uuid4())[:8])
    nombre: str = ""
    sexo: str = "M"  # M, F, O (otro)
    fecha_nacimiento: str = ""
    fecha_defuncion: str = ""
    estado: str = "vivo"  # vivo, fallecido, embarazo, aborto
    notas: str = ""
    condiciones: str = ""  # condiciones médicas
    x: float = 200.0
    y: float = 200.0
    color: str = ""  # color personalizado

    def to_dict(self) -> dict:
        return asdict(self)

    @classmethod
    def from_dict(cls, data: dict) -> 'Persona':
        return cls(**{k: v for k, v in data.items() if k in cls.__dataclass_fields__})


@dataclass
class Relacion:
    """Representa una relación entre dos personas."""
    id: str = field(default_factory=lambda: str(uuid.uuid4())[:8])
    tipo: str = "matrimonio"  # matrimonio, divorcio, separacion, union_libre, conflicto, hijo
    persona_a_id: str = ""
    persona_b_id: str = ""
    notas: str = ""

    def to_dict(self) -> dict:
        return asdict(self)

    @classmethod
    def from_dict(cls, data: dict) -> 'Relacion':
        return cls(**{k: v for k, v in data.items() if k in cls.__dataclass_fields__})


class Genograma:
    """Colección completa de personas y relaciones."""

    def __init__(self):
        self.titulo: str = "Genograma sin título"
        self.autor: str = ""
        self.fecha_creacion: str = datetime.now().strftime("%Y-%m-%d")
        self.personas: dict[str, Persona] = {}
        self.relaciones: dict[str, Relacion] = {}
        self._historial: list = []
        self._historial_pos: int = -1

    def _guardar_estado(self):
        """Guarda estado actual para undo/redo."""
        estado = self.to_dict()
        if self._historial_pos < len(self._historial) - 1:
            self._historial = self._historial[:self._historial_pos + 1]
        self._historial.append(json.dumps(estado))
        self._historial_pos = len(self._historial) - 1
        if len(self._historial) > 50:
            self._historial.pop(0)
            self._historial_pos -= 1

    def deshacer(self) -> bool:
        """Deshace la última acción."""
        if self._historial_pos > 0:
            self._historial_pos -= 1
            estado = json.loads(self._historial[self._historial_pos])
            self._restaurar_estado(estado)
            return True
        return False

    def rehacer(self) -> bool:
        """Rehace la acción deshecha."""
        if self._historial_pos < len(self._historial) - 1:
            self._historial_pos += 1
            estado = json.loads(self._historial[self._historial_pos])
            self._restaurar_estado(estado)
            return True
        return False

    def _restaurar_estado(self, estado: dict):
        """Restaura un estado desde dict."""
        self.titulo = estado.get('titulo', self.titulo)
        self.autor = estado.get('autor', self.autor)
        self.personas.clear()
        for p_data in estado.get('personas', []):
            p = Persona.from_dict(p_data)
            self.personas[p.id] = p
        self.relaciones.clear()
        for r_data in estado.get('relaciones', []):
            r = Relacion.from_dict(r_data)
            self.relaciones[r.id] = r

    def agregar_persona(self, persona: Persona) -> Persona:
        self._guardar_estado()
        self.personas[persona.id] = persona
        return persona

    def eliminar_persona(self, persona_id: str):
        self._guardar_estado()
        if persona_id in self.personas:
            del self.personas[persona_id]
            rels_to_del = [r_id for r_id, r in self.relaciones.items()
                           if r.persona_a_id == persona_id or r.persona_b_id == persona_id]
            for r_id in rels_to_del:
                del self.relaciones[r_id]

    def editar_persona(self, persona_id: str, **kwargs):
        self._guardar_estado()
        if persona_id in self.personas:
            p = self.personas[persona_id]
            for key, val in kwargs.items():
                if hasattr(p, key):
                    setattr(p, key, val)

    def agregar_relacion(self, relacion: Relacion) -> Relacion:
        self._guardar_estado()
        self.relaciones[relacion.id] = relacion
        return relacion

    def eliminar_relacion(self, relacion_id: str):
        self._guardar_estado()
        if relacion_id in self.relaciones:
            del self.relaciones[relacion_id]

    def editar_relacion(self, relacion_id: str, **kwargs):
        self._guardar_estado()
        if relacion_id in self.relaciones:
            r = self.relaciones[relacion_id]
            for key, val in kwargs.items():
                if hasattr(r, key):
                    setattr(r, key, val)

    def get_hijos(self, persona_id: str) -> list[Persona]:
        """Obtiene los hijos de una persona."""
        hijos = []
        for r in self.relaciones.values():
            if r.tipo == "hijo" and r.persona_a_id == persona_id:
                if r.persona_b_id in self.personas:
                    hijos.append(self.personas[r.persona_b_id])
        return hijos

    def get_pareja(self, persona_id: str) -> Optional[Persona]:
        """Obtiene la pareja de una persona."""
        for r in self.relaciones.values():
            if r.tipo in ("matrimonio", "union_libre"):
                if r.persona_a_id == persona_id and r.persona_b_id in self.personas:
                    return self.personas[r.persona_b_id]
                if r.persona_b_id == persona_id and r.persona_a_id in self.personas:
                    return self.personas[r.persona_a_id]
        return None

    def to_dict(self) -> dict:
        return {
            'titulo': self.titulo,
            'autor': self.autor,
            'fecha_creacion': self.fecha_creacion,
            'personas': [p.to_dict() for p in self.personas.values()],
            'relaciones': [r.to_dict() for r in self.relaciones.values()]
        }

    @classmethod
    def from_dict(cls, data: dict) -> 'Genograma':
        g = cls()
        g.titulo = data.get('titulo', 'Sin título')
        g.autor = data.get('autor', '')
        g.fecha_creacion = data.get('fecha_creacion', '')
        for p_data in data.get('personas', []):
            p = Persona.from_dict(p_data)
            g.personas[p.id] = p
        for r_data in data.get('relaciones', []):
            r = Relacion.from_dict(r_data)
            g.relaciones[r.id] = r
        return g

    def to_json(self) -> str:
        return json.dumps(self.to_dict(), indent=2, ensure_ascii=False)

    @classmethod
    def from_json(cls, json_str: str) -> 'Genograma':
        return cls.from_dict(json.loads(json_str))

    def limpiar(self):
        """Limpia todo el genograma."""
        self._guardar_estado()
        self.personas.clear()
        self.relaciones.clear()
        self.titulo = "Genograma sin título"
        self.autor = ""
