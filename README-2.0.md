# MVP 2.0

MVP 2.0 centraliza scripts, documentación, workspaces, Vault cifrado e IA.

## Flujo para el usuario final

1. Instala `MVP-Setup.exe`.
2. Abre MVP.
3. Crea una cuenta o inicia sesión.
4. Empieza a utilizar la aplicación.

El usuario final no necesita conocer la URL ni la Publishable Key de Supabase.

## Funciones

### Cuenta

- Registro con correo y contraseña.
- Inicio y cierre de sesión.
- Recuperación de contraseña por correo.
- Cambio de contraseña desde Configuración.

### Biblioteca

- Crear, editar, eliminar, buscar y copiar scripts.
- Importar archivos individuales.
- Importar carpetas y subcarpetas.
- Formatos:
  - `.ps1`
  - `.py`
  - `.sh`
  - `.bat`
  - `.cmd`
  - `.sql`

### Inteligencia artificial

- Explicar.
- Optimizar.
- Documentar.
- Buscar errores.
- Agregar comentarios.
- La API Key de OpenAI es opcional y se guarda en Windows Credential Manager.

### Vault

- El contenido se cifra localmente mediante AES-GCM.
- Supabase recibe únicamente el contenido cifrado.
- La contraseña maestra no se almacena ni puede recuperarse.

### Sincronización

Se sincronizan por usuario:

- Scripts.
- Favoritos.
- Documentación.
- Workspaces.
- Vault cifrado.

### Actualizaciones

- Consulta GitHub Releases.
- Detecta una versión superior.
- Descarga el instalador adjunto.
- Abre automáticamente el instalador.

## Antes de ejecutar

Edita:

```text
app\core\backend_config.py
```

Reemplaza `test1` y `test2` por tu Project URL y Publishable Key.

Después ejecuta el esquema:

```text
supabase_schema_complete.sql
```

en Supabase SQL Editor.

## Probar desde código

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.\bootstrap.ps1
.\run.ps1
```

## Crear el instalador

```powershell
.\make-installer.ps1
```

Resultado:

```text
installer\MVP-Setup.exe
```

## Recuperación de contraseña

El botón `¿Olvidaste tu contraseña?` envía un correo mediante Supabase.

Debes revisar en Supabase:

```text
Authentication
→ URL Configuration
→ Site URL
```

La recuperación de la contraseña de la cuenta y la contraseña maestra del
Vault son conceptos distintos. La contraseña de la cuenta sí puede cambiarse;
la contraseña maestra de Vault no puede recuperarse porque no se almacena.

## Publicar actualizaciones

1. Cambia `APP_VERSION` en `app/core/version.py`.
2. Cambia `MyAppVersion` en `installer.iss`.
3. Ejecuta `make-installer.ps1`.
4. Crea una GitHub Release, por ejemplo `v2.1.0`.
5. Adjunta `MVP-Setup.exe`.
6. Configura en MVP el repositorio como `propietario/repositorio`.
