from typing import List, Optional
from sqlalchemy.orm import Session
from ..locations.campus import BY_NAME, nearby

try:
    from backend.modules.users.models import Usuario
    from backend.modules.availability.models import Disponibilidad
    from backend.modules.locations.models import Ubicacion
    from backend.modules.interests.service import get_user_interests
except ImportError:
    from modules.users.models import Usuario
    from modules.availability.models import Disponibilidad
    from modules.locations.models import Ubicacion
    from modules.interests.service import get_user_interests

def get_matches_for_user(db: Session, user_id: int) -> Optional[List[dict]]:
    # 1. Verificar si el usuario existe
    target_user = db.query(Usuario).filter(Usuario.id == user_id).first()
    if not target_user:
        return None

    # 2. Obtener los intereses del usuario solicitado
    target_interests = get_user_interests(db, user_id)
    target_interest_names = {i.nombre.strip().lower(): i.nombre for i in target_interests}
    own_location = db.query(Ubicacion).filter_by(usuario_id=user_id).order_by(Ubicacion.id.desc()).first()
    own_zone = BY_NAME.get(own_location.lugar) if own_location else None

    # 3. Consultar todos los demás usuarios que tengan disponibilidad activa
    available_users = (
        db.query(Usuario)
        .join(Disponibilidad, Disponibilidad.usuario_id == Usuario.id)
        .filter(Usuario.id != user_id)
        .filter(Disponibilidad.disponible.is_(True))
        .filter(Disponibilidad.activo.is_(True))
        .distinct()
        .all()
    )

    matches = []
    for candidate in available_users:
        # Ubicación activa del candidato
        loc = (
            db.query(Ubicacion)
            .filter(Ubicacion.usuario_id == candidate.id)
            .filter(Ubicacion.activo.is_(True))
            .order_by(Ubicacion.id.desc())
            .first()
        )
        if not loc:
            continue
        ubicacion_str = loc.lugar
        zone = BY_NAME.get(loc.lugar)

        # Intereses del candidato
        candidate_interests = get_user_interests(db, candidate.id)
        common_interests = []
        for ci in candidate_interests:
            ci_key = ci.nombre.strip().lower()
            if ci_key in target_interest_names:
                common_interests.append(target_interest_names[ci_key])

        matches.append({
            "id": candidate.id,
            "nombre": f"{candidate.nombre} {candidate.apellido}".strip(),
            "apellido": candidate.apellido,
            "carrera": candidate.carrera,
            "ciclo": candidate.ciclo,
            "foto": candidate.foto,
            "descripcion": candidate.descripcion,
            "ubicacion": ubicacion_str,
            "map_x": zone["x"] if zone else None,
            "map_y": zone["y"] if zone else None,
            "zona_cercana": nearby(own_zone, zone) if own_zone and zone else False,
            "intereses_comunes": common_interests,
            "cantidad_intereses_comunes": len(common_interests),
        })

    # 4. Ordenar descendentemente por cantidad de intereses en común
    matches.sort(key=lambda item: item["cantidad_intereses_comunes"], reverse=True)
    return matches
