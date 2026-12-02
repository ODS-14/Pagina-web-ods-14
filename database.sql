CREATE DATABASE IF NOT EXISTS usuarios_app
    CHARACTER SET utf8mb4
    COLLATE utf8mb4_unicode_ci;

USE usuarios_app;

CREATE TABLE IF NOT EXISTS feedback (
    id INT AUTO_INCREMENT PRIMARY KEY,
    tipo ENUM('comentario', 'sugerencia') NOT NULL,
    titulo VARCHAR(150) NOT NULL,
    descripcion TEXT NOT NULL,
    usuario VARCHAR(100) NULL,
    fecha TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

UPDATE feedback
SET tipo = 'comentario'
WHERE tipo NOT IN ('comentario', 'sugerencia');

ALTER TABLE feedback
MODIFY COLUMN tipo ENUM('comentario', 'sugerencia') NOT NULL;
