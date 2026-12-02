CREATE TABLE IF NOT EXISTS creditos (
    id INTEGER PRIMARY KEY,
    email TEXT NOT NULL,
    curso TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS integrantes (
    id INTEGER PRIMARY KEY,
    credito_id INTEGER NOT NULL,
    nombre TEXT NOT NULL,
    orden INTEGER NOT NULL,
    FOREIGN KEY (credito_id) REFERENCES creditos (id)
);

INSERT OR IGNORE INTO creditos (id, email, curso)
VALUES (1, 'contacto@email.com', 'Cuarto año 4°');

INSERT OR IGNORE INTO integrantes (id, credito_id, nombre, orden)
VALUES
    (1, 1, 'Newen Naz', 1),
    (2, 1, 'Lucio Rodriguez', 2),
    (3, 1, 'Ramiro Juarez', 3),
    (4, 1, 'Thiago Torres', 4);
