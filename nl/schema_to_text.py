from nl.schema import get_database_schema


# Descripciones opcionales (clave → semántica)
COLUMN_DESCRIPTIONS = {

    # =====================
    # Alineaciones
    # =====================
    "Alineaciones.idAlineacion": "unique identifier of the lineup entry",
    "Alineaciones.idJugador": "identifier of the player in the lineup",
    "Alineaciones.idEquipo": "identifier of the team the lineup belongs to",
    "Alineaciones.idPartido": "identifier of the match",
    "Alineaciones.Titular": "whether the player was in the starting lineup",
    "Alineaciones.Dorsal": "shirt number worn by the player in the match",

    # =====================
    # Arbitros
    # =====================
    "Arbitros.idArbitro": "unique identifier of the referee",
    "Arbitros.NombreArbitro": "first name of the referee",
    "Arbitros.ApellidosArbitro": "last name of the referee",
    "Arbitros.Delegacion": "regional delegation or association of the referee",

    # =====================
    # Campos
    # =====================
    "Campos.idCampo": "unique identifier of the football field",
    "Campos.NombreCampo": "name of the football field or stadium",
    "Campos.CodigoWeb": "external website identifier of the field",
    "Campos.Terreno": "type of pitch surface (e.g. natural grass, artificial turf)",
    "Campos.Direccion": "street address of the football field",
    "Campos.Localidad": "city or town where the field is located",
    "Campos.Provincia": "province where the field is located",

    # =====================
    # Clubes
    # =====================
    "Clubes.idClub": "unique identifier of the club",
    "Clubes.NombreClub": "official name of the football club",
    "Clubes.Localidad": "city or town where the club is based",
    "Clubes.Delegacion": "regional delegation or association of the club",
    "Clubes.Provincia": "province where the club is based",
    "Clubes.slug": "URL-friendly identifier of the club",

    # =====================
    # Competiciones
    # =====================
    "Competiciones.idCompeticion": "unique identifier of the competition",
    "Competiciones.NombreCompeticion": "official name of the competition",
    "Competiciones.Categoria": "age or category of the competition",
    "Competiciones.EdadMaxima": "maximum allowed age for players in the competition",
    "Competiciones.Organizador": "organizing body of the competition",
    "Competiciones.slug": "URL-friendly identifier of the competition",
    "Competiciones.CodigoWeb": "external website identifier of the competition",
    "Competiciones.Nivel": "competitive level of the competition",
    "Competiciones.Abreviatura": "short abbreviation of the competition name",

    # =====================
    # CuerpoTecnico
    # =====================
    "CuerpoTecnico.idStaff": "unique identifier of a staff member",
    "CuerpoTecnico.NombreStaff": "first name of the staff member",
    "CuerpoTecnico.ApellidoStaff": "last name of the staff member",

    # =====================
    # Equipos
    # =====================
    "Equipos.idEquipo": "unique identifier of the team",
    "Equipos.idClub": "identifier of the club the team belongs to",
    "Equipos.Categoria": "age category of the team",
    "Equipos.Nivel": "competitive level of the team",
    "Equipos.idGrupo": "identifier of the group or league the team competes in",
    "Equipos.slug": "URL-friendly identifier of the team",

    # =====================
    # Eventos
    # =====================
    "Eventos.idEvento": "unique identifier of the match event",
    "Eventos.idPartido": "identifier of the match where the event occurred",
    "Eventos.idEquipo": "identifier of the team involved in the event",
    "Eventos.idJugador": "identifier of the player involved in the event",
    "Eventos.Minuto": "minute of the match when the event occurred",
    "Eventos.TipoEvento": "type of event (e.g. goal, yellow card, red card)",

    # =====================
    # Grupos
    # =====================
    "Grupos.idGrupo": "unique identifier of the group or league",
    "Grupos.idCompeticion": "identifier of the competition the group belongs to",
    "Grupos.NumeroGrupo": "group number within the competition",
    "Grupos.Temporada": "season of the competition (e.g. 2023/2024)",
    "Grupos.Region": "geographical region of the group",
    "Grupos.slug": "URL-friendly identifier of the group",

    # =====================
    # Jugadores
    # =====================
    "Jugadores.idJugador": "unique identifier of the player",
    "Jugadores.NombreJugador": "first name of the player",
    "Jugadores.ApellidosJugador": "last name of the player",

    # =====================
    # JugadoresEquipos
    # =====================
    "JugadoresEquipos.idJugadorEquipo": "unique identifier of the player-team relationship",
    "JugadoresEquipos.idJugador": "identifier of the player",
    "JugadoresEquipos.idEquipo": "identifier of the team",

    # =====================
    # Partidos
    # =====================
    "Partidos.idPartido": "unique identifier of the match",
    "Partidos.idEquipoLocal": "identifier of the home team",
    "Partidos.idEquipoVisitante": "identifier of the away team",
    "Partidos.EstadoPartido": "current status of the match (e.g. scheduled, finished)",
    "Partidos.GolesLocal": "number of goals scored by the home team",
    "Partidos.GolesVisitante": "number of goals scored by the away team",
    "Partidos.idCampo": "identifier of the field where the match was played",
    "Partidos.idArbitro": "identifier of the referee of the match",
    "Partidos.FechaPartido": "date when the match was played",
    "Partidos.HoraPartido": "kick-off time of the match",
    "Partidos.Jornada": "matchday number within the competition",
    "Partidos.idGrupo": "identifier of the group or league of the match",

    # =====================
    # StaffEquipos
    # =====================
    "StaffEquipos.idStaffEquipo": "unique identifier of the staff-team relationship",
    "StaffEquipos.idStaff": "identifier of the staff member",
    "StaffEquipos.idEquipo": "identifier of the team",

    # =====================
    # StaffPartidos
    # =====================
    "StaffPartidos.idStaffPartido": "unique identifier of the staff-match relationship",
    "StaffPartidos.idEquipo": "identifier of the team",
    "StaffPartidos.idPartido": "identifier of the match",
    "StaffPartidos.idStaff": "identifier of the staff member",
    "StaffPartidos.Rol": "role of the staff member in the match (e.g. coach, assistant)",
}

def schema_to_text(schema: dict) -> str:
    """
    Convierte el esquema de la base de datos en texto descriptivo
    para ser usado en prompts NL2SQL.
    """

    lines = []

    for table, columns in schema.items():
        lines.append(f"Table {table}:")
        for column, dtype in columns.items():
            key = f"{table}.{column}"
            description = COLUMN_DESCRIPTIONS.get(key, "")
            if description:
                lines.append(f"- {column} ({dtype}): {description}")
            else:
                lines.append(f"- {column} ({dtype})")
        lines.append("")  # línea en blanco entre tablas

    return "\n".join(lines)


if __name__ == "__main__":
    schema = get_database_schema()
    print(schema_to_text(schema))
