# Manual de despliegue — Biblioteca Digital

## 1. Arquitectura y requisitos

Servicios:
- **frontend:** Nginx, página web.
- **api:** Flask, desplegada con dos réplicas.
- **postgres:** PostgreSQL 16.
- **dns:** dnsmasq para DNS interno.
- **bastion:** acceso SSH administrativo.
- **netdata:** monitoreo.

Requisitos del host:
- Ubuntu Server 24.04 o distribución compatible.
- Docker Engine, Docker Compose plugin y Git.
- Acceso a Internet para descargar imágenes y construir servicios.
- Puerto 8080 para la web y puerto 2222 para Bastion en el host.
- Netdata publicado únicamente en `127.0.0.1:19999`.

## 2. Clonar el repositorio

```bash
git clone https://github.com/JeremiasDonoso/biblioteca-digital.git
cd biblioteca-digital
```

## 3. Configurar variables de entorno

Crear el archivo local desde la plantilla:

```bash
cp .env.example .env
nano .env
```

Ejemplo de contenido:

```dotenv
DB_HOST=postgres.biblioteca.local
DB_NAME=biblioteca
DB_USER=biblioteca
DB_PASSWORD=CAMBIAR_POR_UNA_CLAVE_SEGURA

POSTGRES_DB=biblioteca
POSTGRES_USER=biblioteca
POSTGRES_PASSWORD=CAMBIAR_POR_UNA_CLAVE_SEGURA
```

`DB_PASSWORD` debe coincidir con `POSTGRES_PASSWORD`. Sustituye por una contraseña segura. No subas `.env` a GitHub.

Restringir permisos:

```bash
chmod 600 .env
```

## 4. Preparar la clave SSH de Bastion

Bastion utiliza autenticación por clave pública. La clave privada permanece en el equipo administrador y nunca se sube al repositorio.

Generar una clave Ed25519 en el equipo administrador:

```bash
ssh-keygen -t ed25519 -f ~/.ssh/admin_key
```

O en Windows PowerShell:

```powershell
ssh-keygen -t ed25519 -f "$HOME\.ssh\admin_key"
```

Crear el directorio de claves del proyecto:

```bash
mkdir -p bastion/keys
```

Copiar el contenido de `admin_key.pub` a:

```text
bastion/keys/authorized_keys
```

Puede editarse con:

```bash
nano bastion/keys/authorized_keys
```

El archivo debe contener la clave pública completa, en una sola línea. Debe existir y no estar vacío antes de construir Bastion. La carpeta `bastion/keys/` debe permanecer excluida de Git. Nunca compartir ni versionar la clave privada.

## 5. Construir e iniciar los servicios

Desde la raíz del proyecto:

```bash
docker compose config
docker compose build
docker compose up -d --scale api=2
```

Comprobar el estado:

```bash
docker compose ps
```

Consultar registros:

```bash
docker compose logs
docker compose logs -f api
docker compose logs -f postgres
docker compose logs -f bastion
```

El servicio `api` es escalable: no cuenta con `container_name` fijo ni una misma IP estática para todas las réplicas.

## 6. Verificar la aplicación

Desde el navegador del host:

```text
http://localhost:8080
```

Pruebas desde la terminal:

```bash
curl -i http://localhost:8080
curl -i http://localhost:8080/api/libros
```

Para observar balanceo de carga entre las réplicas:

```bash
for i in $(seq 1 10); do
  curl -s http://localhost:8080/api/instancia
  echo
done
```

Las respuestas deben mostrar las identidades de las dos instancias a lo largo de las solicitudes.

## 7. Conexión administrativa mediante Bastion

Bastion es el punto de entrada SSH para la administración. PostgreSQL no publica el puerto 5432 en el host; el administrador entra primero a Bastion y luego se conecta por la red interna de Docker.

### 7.1. Desde el host

Compose publica el puerto 22 del contenedor como el puerto 2222 del host:

```bash
ssh -i ~/.ssh/admin_key administrador@127.0.0.1 -p 2222
```

En Windows PowerShell:

```powershell
ssh -i "$HOME\.ssh\admin_key" administrador@127.0.0.1 -p 2222
```

Si Ubuntu Server está en VirtualBox NAT y se configuró el reenvío del puerto host 2223 al puerto 2222 de Ubuntu, desde Windows:

```powershell
ssh -i "$HOME\.ssh\admin_key" administrador@127.0.0.1 -p 2223
```

El puerto depende completamente de las reglas de reenvío de VirtualBox.

### 7.2. Desde Bastion a PostgreSQL

Una vez dentro de Bastion:

```bash
psql -h 172.30.30.80 -U biblioteca -d biblioteca
```

Introducir la contraseña configurada para PostgreSQL cuando se solicite.

Ejemplo de consultas:

```sql
SELECT id, titulo, autor, anio
FROM libros
ORDER BY id;

UPDATE libros
SET anio = -800
WHERE id = 5
RETURNING id, titulo, autor, anio;

UPDATE libros
SET anio = NULL
WHERE id = 5
RETURNING id, titulo, autor, anio;
```

Salir de `psql` con `\q` y salir de Bastion con `exit`.

La dirección `172.30.30.80` corresponde al IPAM utilizado en la configuración probada. Si cambia el direccionamiento, actualizar este comando o utilizar un nombre DNS interno que esté configurado y probado.

## 8. DNS interno

El servicio `dns` utiliza dnsmasq, configurado en `dns/dnsmasq.conf`. Para probar una resolución desde un contenedor que tenga `getent`:

```bash
docker exec biblioteca-digital-api-1 getent hosts postgres.biblioteca.local
```

Nginx utiliza el DNS interno de Docker para resolver el nombre de servicio `api` y distribuir las solicitudes entre las réplicas. No se fija `api.biblioteca.local` a la IP de una sola réplica si se quiere representar ambas.

## 9. Monitoreo con Netdata

Netdata está publicado únicamente en `127.0.0.1:19999`. Desde el host, abrir:

```text
http://127.0.0.1:19999
```

Si Ubuntu Server está en VirtualBox y se administra desde Windows mediante SSH, crear un túnel en PowerShell:

```powershell
ssh -N -L 19999:127.0.0.1:19999 osboxes@127.0.0.1 -p 2222
```

Mantener esa terminal abierta y visitar `http://127.0.0.1:19999` en el navegador de Windows.

## 10. Acceso desde otros dispositivos de la red local

Para permitir que otros dispositivos de la misma red accedan a la web:

1. Configurar una interfaz de Ubuntu Server en modo puente (Bridged Adapter) en VirtualBox.
2. Obtener la IP local de Ubuntu:

   ```bash
   ip -br addr
   ```

3. Desde otro dispositivo conectado a la misma red, abrir:

   ```text
   http://IP_LOCAL_DE_UBUNTU:8080
   ```

## 11. Comandos de operación

Ver estado:

```bash
docker compose ps
```

Detener servicios sin eliminar volúmenes:

```bash
docker compose stop
```

Iniciar servicios existentes:

```bash
docker compose start
```

Detener y eliminar contenedores y redes de Compose:

```bash
docker compose down
```

No utilizar `docker compose down -v` salvo que se quiera eliminar también el volumen de datos de PostgreSQL.

## 12. Consideraciones de seguridad

- No publicar el puerto 5432 de PostgreSQL en el host ni en Internet.
- Mantener PostgreSQL en `backend-net` con `internal: true`.
- No publicar directamente el puerto de la API.
- Mantener la clave privada SSH fuera del repositorio.
- Mantener `.env` y `bastion/keys/` excluidos de Git.
- Restringir el acceso SSH a Bastion a equipos o redes administrativas autorizadas.

## 13. Lista de verificación

- [ ] Repositorio clonado.
- [ ] `.env` creado y completado localmente.
- [ ] Permisos de `.env` restringidos.
- [ ] Clave SSH generada y clave pública instalada en `bastion/keys/authorized_keys`.
- [ ] `docker compose config` finaliza sin errores.
- [ ] Imágenes construidas.
- [ ] Servicios iniciados.
- [ ] Dos réplicas de API en ejecución.
- [ ] Página web accesible.
- [ ] API devuelve los libros.
- [ ] Bastion acepta la clave SSH.
- [ ] Bastion puede conectarse a PostgreSQL.
- [ ] Netdata accesible mediante localhost o túnel SSH.
- [ ] PostgreSQL y API no están publicados directamente en el host.
- [ ] `.env` y claves privadas no están versionados.

## 14. Comandos rápidos para la presentación

Acceder a la terminal de Ubuntu Server:

```powershell
ssh osboxes@127.0.0.1 -p 2222
```

Acceder a la terminal por Bastion:

```powershell
ssh -v -i "$HOME\.ssh\admin_key" administrador@127.0.0.1 -p 2223
```

Abrir tunel Netdata

```powershell
ssh -N -L 19999:127.0.0.1:19999 osboxes@127.0.0.1 -p 2222
```

Entrar a Dashboard Netdata

```text
http://127.0.0.1:19999
```

Entrar a Biblioteca Digital

```text
http://127.0.0.1:8080
```
