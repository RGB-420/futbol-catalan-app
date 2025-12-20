def get_relations():
    """
    Devuelve las relaciones entre tablas para NL2SQL.
    Cada relación describe cómo se conectan dos entidades.
    """

    return [

        # =====================
        # Alineaciones
        # =====================
        {
            "from_table": "Alineaciones",
            "from_column": "idJugador",
            "to_table": "Jugadores",
            "to_column": "idJugador",
            "type": "many-to-one",
            "description": "each lineup entry refers to one player"
        },
        {
            "from_table": "Alineaciones",
            "from_column": "idEquipo",
            "to_table": "Equipos",
            "to_column": "idEquipo",
            "type": "many-to-one",
            "description": "each lineup entry refers to one team"
        },
        {
            "from_table": "Alineaciones",
            "from_column": "idPartido",
            "to_table": "Partidos",
            "to_column": "idPartido",
            "type": "many-to-one",
            "description": "each lineup entry belongs to one match"
        },

        # =====================
        # Partidos
        # =====================
        {
            "from_table": "Partidos",
            "from_column": "idEquipoLocal",
            "to_table": "Equipos",
            "to_column": "idEquipo",
            "type": "many-to-one",
            "description": "this column identifies the home team of the match"
        },
        {
            "from_table": "Partidos",
            "from_column": "idEquipoVisitante",
            "to_table": "Equipos",
            "to_column": "idEquipo",
            "type": "many-to-one",
            "description": "this column identifies the away team of the match"
        },
        {
            "from_table": "Partidos",
            "from_column": "idCampo",
            "to_table": "Campos",
            "to_column": "idCampo",
            "type": "many-to-one",
            "description": "field where the match was played"
        },
        {
            "from_table": "Partidos",
            "from_column": "idArbitro",
            "to_table": "Arbitros",
            "to_column": "idArbitro",
            "type": "many-to-one",
            "description": "referee of the match"
        },
        {
            "from_table": "Partidos",
            "from_column": "idGrupo",
            "to_table": "Grupos",
            "to_column": "idGrupo",
            "type": "many-to-one",
            "description": "group or league of the match"
        },

        # =====================
        # Eventos
        # =====================
        {
            "from_table": "Eventos",
            "from_column": "idPartido",
            "to_table": "Partidos",
            "to_column": "idPartido",
            "type": "many-to-one",
            "description": "match where the event occurred"
        },
        {
            "from_table": "Eventos",
            "from_column": "idJugador",
            "to_table": "Jugadores",
            "to_column": "idJugador",
            "type": "many-to-one",
            "description": "player involved in the event"
        },
        {
            "from_table": "Eventos",
            "from_column": "idEquipo",
            "to_table": "Equipos",
            "to_column": "idEquipo",
            "type": "many-to-one",
            "description": "team involved in the event"
        },

        # =====================
        # Equipos
        # =====================
        {
            "from_table": "Equipos",
            "from_column": "idClub",
            "to_table": "Clubes",
            "to_column": "idClub",
            "type": "many-to-one",
            "description": "club the team belongs to"
        },
        {
            "from_table": "Equipos",
            "from_column": "idGrupo",
            "to_table": "Grupos",
            "to_column": "idGrupo",
            "type": "many-to-one",
            "description": "group or league the team competes in"
        },

        # =====================
        # Grupos
        # =====================
        {
            "from_table": "Grupos",
            "from_column": "idCompeticion",
            "to_table": "Competiciones",
            "to_column": "idCompeticion",
            "type": "many-to-one",
            "description": "competition the group belongs to"
        },

        # =====================
        # JugadoresEquipos
        # =====================
        {
            "from_table": "JugadoresEquipos",
            "from_column": "idJugador",
            "to_table": "Jugadores",
            "to_column": "idJugador",
            "type": "many-to-one",
            "description": "player in the player-team relationship"
        },
        {
            "from_table": "JugadoresEquipos",
            "from_column": "idEquipo",
            "to_table": "Equipos",
            "to_column": "idEquipo",
            "type": "many-to-one",
            "description": "team in the player-team relationship"
        },

        # =====================
        # Staff
        # =====================
        {
            "from_table": "StaffEquipos",
            "from_column": "idStaff",
            "to_table": "CuerpoTecnico",
            "to_column": "idStaff",
            "type": "many-to-one",
            "description": "staff member assigned to the team"
        },
        {
            "from_table": "StaffEquipos",
            "from_column": "idEquipo",
            "to_table": "Equipos",
            "to_column": "idEquipo",
            "type": "many-to-one",
            "description": "team the staff member belongs to"
        },
        {
            "from_table": "StaffPartidos",
            "from_column": "idStaff",
            "to_table": "CuerpoTecnico",
            "to_column": "idStaff",
            "type": "many-to-one",
            "description": "staff member involved in the match"
        },
        {
            "from_table": "StaffPartidos",
            "from_column": "idEquipo",
            "to_table": "Equipos",
            "to_column": "idEquipo",
            "type": "many-to-one",
            "description": "team of the staff member in the match"
        },
        {
            "from_table": "StaffPartidos",
            "from_column": "idPartido",
            "to_table": "Partidos",
            "to_column": "idPartido",
            "type": "many-to-one",
            "description": "match where the staff member participated"
        },
    ]
