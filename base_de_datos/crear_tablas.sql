USE plomeros_db;
GO

CREATE TABLE rubros (
	id INT IDENTITY(1,1) PRIMARY KEY, 
	nombre NVARCHAR (100) NOT NULL UNIQUE
);

CREATE TABLE usuarios(
	id INT IDENTITY(1,1) PRIMARY KEY,
	nombre NVARCHAR(100) NOT NULL,
	email NVARCHAR(100) NOT NULL UNIQUE,
	password_hash NVARCHAR(255) NOT NULL,
	rol NVARCHAR(20) NOT NULL,
	fecha_registro DATETIME2 NOT NULL DEFAULT SYSDATETIME(),
	CONSTRAINT CK_usuarios_rol
		CHECK (rol IN ('cliente', 'profesional'))
);

CREATE TABLE perfiles_profesionales(
	id INT IDENTITY(1,1) PRIMARY KEY,
	usuario_id INT NOT NULL UNIQUE,
	descripcion NVARCHAR(500),
	zona NVARCHAR(50) NOT NULL,
	telefono NVARCHAR(20),
	CONSTRAINT FK_perfiles_usuarios
		FOREIGN KEY (usuario_id) REFERENCES usuarios(id)
);

CREATE TABLE profesional_rubro(
	profesional_id INT NOT NULL,
	rubro_id INT NOT NULL,
	CONSTRAINT PK_profesional_rubro
		PRIMARY KEY (profesional_id, rubro_id),
	CONSTRAINT FK_profrubro_perfil
		FOREIGN KEY (profesional_id) REFERENCES perfiles_profesionales(id),
	CONSTRAINT FK_profrubro_rubro
		FOREIGN KEY (rubro_id) REFERENCES rubros(id)
);

CREATE TABLE membresias(
	id INT IDENTITY(1,1) PRIMARY KEY,
	profesional_id INT NOT NULL,
	fecha_inicio DATETIME2 NOT NULL,
	fecha_vencimiento DATETIME2 NOT NULL,
	estado NVARCHAR(20) NOT NULL,
	CONSTRAINT FK_membresias_perfil
		FOREIGN KEY (profesional_id) REFERENCES perfiles_profesionales(id),
	CONSTRAINT CK_membresias_estado
		CHECK (estado IN ('activa', 'vencida')),
	CONSTRAINT CK_membresias_fechas
		CHECK (fecha_inicio < fecha_vencimiento)
);

CREATE TABLE solicitudes(
	id INT IDENTITY(1,1) PRIMARY KEY,
	cliente_id INT NOT NULL,
	profesional_id INT NOT NULL,
	rubro_id INT NOT NULL, 
	descripcion NVARCHAR(500)  NOT NULL,
	direccion NVARCHAR(200) NOT NULL,
	estado NVARCHAR(20) NOT NULL DEFAULT('pendiente'),
	fecha_creacion DATETIME2 NOT NULL DEFAULT SYSDATETIME(),
	CONSTRAINT FK_solicitudes_cliente
		FOREIGN KEY (cliente_id) REFERENCES usuarios(id),
	CONSTRAINT FK_solicitudes_profesional
		FOREIGN KEY (profesional_id) REFERENCES perfiles_profesionales(id),
	CONSTRAINT FK_solicitudes_rubro
		FOREIGN KEY (rubro_id) REFERENCES rubros(id),
	CONSTRAINT CK_solicitudes_estado
		CHECK (estado IN ('pendiente', 'aceptada', 'rechazada', 
		'finalizada', 'cancelada'))
);

CREATE TABLE resenas(
	id INT IDENTITY(1,1) PRIMARY KEY,
	solicitud_id INT NOT NULL UNIQUE,
	puntuacion INT NOT NULL,
	comentario NVARCHAR(500),
	fecha DATETIME2 NOT NULL DEFAULT SYSDATETIME(),
	CONSTRAINT FK_resenas_solicitud
		FOREIGN KEY (solicitud_id) REFERENCES solicitudes(id),
	CONSTRAINT CK_resenas_puntuacion
		CHECK (puntuacion BETWEEN 1 AND 5)
);