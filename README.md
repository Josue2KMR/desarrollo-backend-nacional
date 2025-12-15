# 🚀 API REST con FastAPI, JWT y PostgreSQL

API REST completa con autenticación mediante JWT y operaciones CRUD sobre una entidad de publicaciones (posts).

## 📋 Descripción

Este proyecto implementa una API backend que permite:
- Registro y autenticación de usuarios con JWT
- Operaciones CRUD completas sobre publicaciones
- Eliminación lógica de registros
- Validación de permisos mediante tokens

## 🛠️ Tecnologías Utilizadas

- **Python 3.8+**
- **FastAPI** - Framework web moderno para APIs
- **PostgreSQL** - Base de datos relacional
- **SQLAlchemy** - ORM para Python
- **JWT (JSON Web Tokens)** - Autenticación segura
- **Passlib + Bcrypt** - Hashing de contraseñas
- **Uvicorn** - Servidor ASGI

## 📦 Dependencias

```txt
fastapi
uvicorn[standard]
sqlalchemy
psycopg2-binary
python-jose[cryptography]
passlib[bcrypt]
python-dotenv
```

## 🗄️ Configuración de Base de Datos

### 1. Crear la base de datos en PostgreSQL

```sql
CREATE DATABASE fastapi_project;
```

### 2. Crear las tablas

```sql
-- Tabla de usuarios
CREATE TABLE users (
    id SERIAL PRIMARY KEY,
    username VARCHAR(50) UNIQUE NOT NULL,
    email VARCHAR(100) UNIQUE NOT NULL,
    hashed_password VARCHAR(255) NOT NULL,
    is_active BOOLEAN DEFAULT TRUE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Tabla de publicaciones
CREATE TABLE posts (
    id SERIAL PRIMARY KEY,
    title VARCHAR(200) NOT NULL,
    content TEXT NOT NULL,
    user_id INTEGER NOT NULL REFERENCES users(id),
    is_deleted BOOLEAN DEFAULT FALSE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Usuario de prueba (usuario: admin, password: admin123)
INSERT INTO users (username, email, hashed_password) 
VALUES (
    'admin',
    'admin@example.com',
    '$2b$12$LQv3c1yqBWVHxkd0LHAkCOYz6TtxMQJqhN8/LewY5UpRKYH.Xda3u'
);
```

## ⚙️ Instalación y Configuración

### 1. Instalar dependencias

```bash
pip install -r requirements.txt
```

### 2. Ejecutar el servidor

```bash
uvicorn app.main:app --reload
```

El servidor estará corriendo en: **http://127.0.0.1:8000**

## 📚 Documentación de la API

Una vez iniciado el servidor, podés acceder a la documentación interactiva:

- **Swagger UI**: http://127.0.0.1:8000/docs
- **ReDoc**: http://127.0.0.1:8000/redoc

## 🔑 Endpoints Disponibles

### Autenticación

| Método | Endpoint | Descripción |
|--------|----------|-------------|
| POST | `/register` | Registrar nuevo usuario |
| POST | `/login` | Iniciar sesión (obtener token) |
| GET | `/me` | Información del usuario actual |

### Posts (requieren autenticación)

| Método | Endpoint | Descripción |
|--------|----------|-------------|
| GET | `/posts` | Listar todos los posts |
| GET | `/posts/{id}` | Obtener un post específico |
| POST | `/posts` | Crear nuevo post |
| PUT | `/posts/{id}` | Actualizar post |
| DELETE | `/posts/{id}` | Eliminar post (lógico) |

## 🧪 Ejemplos de Uso

### 1. Registrar un usuario

```bash
curl -X POST "http://127.0.0.1:8000/register" \
  -H "Content-Type: application/json" \
  -d '{
    "username": "testuser",
    "email": "test@example.com",
    "password": "password123"
  }'
```

### 2. Iniciar sesión

```bash
curl -X POST "http://127.0.0.1:8000/login" \
  -H "Content-Type: application/json" \
  -d '{
    "username": "admin",
    "password": "admin123"
  }'
```

Respuesta:
```json
{
  "access_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
  "token_type": "bearer"
}
```

### 3. Crear un post (con token)

```bash
curl -X POST "http://127.0.0.1:8000/posts" \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer TU_TOKEN_AQUI" \
  -d '{
    "title": "Mi primer post",
    "content": "Este es el contenido de mi post"
  }'
```

### 4. Listar posts

```bash
curl -X GET "http://127.0.0.1:8000/posts" \
  -H "Authorization: Bearer TU_TOKEN_AQUI"
```

### 5. Actualizar un post

```bash
curl -X PUT "http://127.0.0.1:8000/posts/1" \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer TU_TOKEN_AQUI" \
  -d '{
    "title": "Título actualizado",
    "content": "Contenido actualizado"
  }'
```

### 6. Eliminar un post (eliminación lógica)

```bash
curl -X DELETE "http://127.0.0.1:8000/posts/1" \
  -H "Authorization: Bearer TU_TOKEN_AQUI"
```

## 🔐 Seguridad

- Las contraseñas se hashean con **bcrypt**
- La autenticación se maneja mediante **JWT**
- Los tokens expiran después de 30 minutos (configurable)
- Solo el dueño de un post puede editarlo o eliminarlo
- Eliminación lógica: los posts no se borran físicamente


## ✅ Cumplimiento de Requisitos

- ✅ Autenticación con JWT
- ✅ Endpoint de login
- ✅ Listado de registros
- ✅ Creación de registros
- ✅ Edición de registros
- ✅ Eliminación lógica
- ✅ Validación de token en todos los endpoints protegidos
- ✅ Conexión a PostgreSQL
- ✅ Documentación completa

## 👤 Credenciales de Prueba

- **Usuario**: `admin`
- **Contraseña**: `admin123`

## 🐛 Troubleshooting

### Error de conexión a PostgreSQL

Verificá que:
- PostgreSQL está corriendo
- Las credenciales en `.env` son correctas
- La base de datos `fastapi_project` existe

### Error "ModuleNotFoundError"

```bash
pip install -r requirements.txt
```

### Token inválido o expirado

Los tokens expiran después de 30 minutos. Hacé login nuevamente para obtener un nuevo token.