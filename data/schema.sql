CREATE TABLE nadadores (
    id INTEGER PRIMARY KEY,
    nombre VARCHAR(120) NOT NULL,
    fecha_nacimiento DATE,
    sexo VARCHAR(20),
    club VARCHAR(120),
    categoria VARCHAR(50),
    nivel_actual VARCHAR(50),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE estilos (
    id INTEGER PRIMARY KEY,
    nombre VARCHAR(40) NOT NULL UNIQUE
);

CREATE TABLE pruebas (
    id INTEGER PRIMARY KEY,
    estilo_id INTEGER NOT NULL,
    distancia_m INTEGER NOT NULL,
    piscina_m INTEGER NOT NULL,
    descripcion VARCHAR(120),
    FOREIGN KEY (estilo_id) REFERENCES estilos(id)
);

CREATE TABLE sesiones (
    id INTEGER PRIMARY KEY,
    nadador_id INTEGER NOT NULL,
    fecha TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    tipo_sesion VARCHAR(50),
    entrenador VARCHAR(120),
    observaciones TEXT,
    FOREIGN KEY (nadador_id) REFERENCES nadadores(id)
);

CREATE TABLE videos (
    id INTEGER PRIMARY KEY,
    sesion_id INTEGER NOT NULL,
    prueba_id INTEGER,
    ruta_archivo TEXT NOT NULL,
    fps REAL,
    ancho INTEGER,
    alto INTEGER,
    duracion_s REAL,
    camara VARCHAR(60),
    estado_procesamiento VARCHAR(40) DEFAULT 'pendiente',
    FOREIGN KEY (sesion_id) REFERENCES sesiones(id),
    FOREIGN KEY (prueba_id) REFERENCES pruebas(id)
);

CREATE TABLE segmentos (
    id INTEGER PRIMARY KEY,
    video_id INTEGER NOT NULL,
    tipo_segmento VARCHAR(40) NOT NULL,
    largo_numero INTEGER,
    inicio_s REAL NOT NULL,
    fin_s REAL NOT NULL,
    FOREIGN KEY (video_id) REFERENCES videos(id)
);

CREATE TABLE metricas_biomecanicas (
    id INTEGER PRIMARY KEY,
    segmento_id INTEGER NOT NULL,
    estilo_id INTEGER,
    swolf REAL,
    frecuencia_ciclo REAL,
    eficiencia_brazada REAL,
    angulo_entrada_mano REAL,
    horizontalidad REAL,
    velocidad_m_s REAL,
    cadencia_patada REAL,
    indice_fatiga REAL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (segmento_id) REFERENCES segmentos(id),
    FOREIGN KEY (estilo_id) REFERENCES estilos(id)
);

CREATE TABLE eventos_tecnicos (
    id INTEGER PRIMARY KEY,
    segmento_id INTEGER NOT NULL,
    tipo_evento VARCHAR(50) NOT NULL,
    timestamp_s REAL NOT NULL,
    valor_real REAL,
    valor_texto VARCHAR(120),
    FOREIGN KEY (segmento_id) REFERENCES segmentos(id)
);

CREATE TABLE marcas_historicas (
    id INTEGER PRIMARY KEY,
    nadador_id INTEGER NOT NULL,
    prueba_id INTEGER NOT NULL,
    competencia VARCHAR(150),
    fecha DATE,
    tiempo_s REAL NOT NULL,
    posicion VARCHAR(40),
    fuente VARCHAR(255),
    es_oficial BOOLEAN DEFAULT 1,
    FOREIGN KEY (nadador_id) REFERENCES nadadores(id),
    FOREIGN KEY (prueba_id) REFERENCES pruebas(id)
);

CREATE TABLE consultas_entrenador (
    id INTEGER PRIMARY KEY,
    nadador_id INTEGER,
    sesion_id INTEGER,
    pregunta TEXT NOT NULL,
    respuesta TEXT NOT NULL,
    contexto_usado TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (nadador_id) REFERENCES nadadores(id),
    FOREIGN KEY (sesion_id) REFERENCES sesiones(id)
);

CREATE TABLE documentos_conocimiento (
    id INTEGER PRIMARY KEY,
    titulo VARCHAR(255) NOT NULL,
    tipo_documento VARCHAR(50),
    fuente VARCHAR(255),
    contenido TEXT NOT NULL,
    embedding_ref VARCHAR(255),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE microciclos (
    id INTEGER PRIMARY KEY,
    nadador_id INTEGER NOT NULL,
    fecha_inicio DATE NOT NULL,
    objetivo VARCHAR(255) NOT NULL,
    debilidades_detectadas TEXT,
    plan_json TEXT NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (nadador_id) REFERENCES nadadores(id)
);

CREATE INDEX idx_sesiones_nadador ON sesiones(nadador_id);
CREATE INDEX idx_videos_sesion ON videos(sesion_id);
CREATE INDEX idx_segmentos_video ON segmentos(video_id);
CREATE INDEX idx_metricas_segmento ON metricas_biomecanicas(segmento_id);
CREATE INDEX idx_marcas_nadador_prueba ON marcas_historicas(nadador_id, prueba_id);
CREATE INDEX idx_consultas_nadador ON consultas_entrenador(nadador_id);