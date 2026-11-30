CREATE TABLE IF NOT EXISTS libros (
    id SERIAL PRIMARY KEY,
    titulo VARCHAR(150) NOT NULL,
    autor VARCHAR(120) NOT NULL,
    anio INTEGER
);

INSERT INTO libros (titulo, autor, anio) VALUES
    ('Cien años de soledad', 'Gabriel García Márquez', 1967),
    ('Don Quijote de la Mancha', 'Miguel de Cervantes', 1605),
    ('El principito', 'Antoine de Saint-Exupéry', 1943),
    ('1984', 'George Orwell', 1949),
    ('La Odisea', 'Homero', NULL);
