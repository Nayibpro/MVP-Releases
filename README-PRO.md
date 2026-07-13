# MVP 1.1 — Pro Features

Esta edición agrega:

- AI Assistant integrado con los scripts guardados.
- Importación masiva de scripts.
- Comprobación automática de actualizaciones.
- Descarga y ejecución del instalador publicado en GitHub Releases.
- Sincronización cloud mediante Supabase.
- Recuperación de contraseña por correo.
- Cambio de contraseña para usuarios autenticados.
- Vault cifrado localmente con AES-GCM.

## Importación automática

En Biblioteca aparecen:

```text
Importar archivos
Importar carpeta
```

Formatos compatibles:

```text
.ps1
.py
.sh
.bat
.cmd
.sql
```

Al importar una carpeta, MVP busca scripts también en subcarpetas y los
sincroniza con Supabase.

## Actualizaciones automáticas

En Configuración escribe el repositorio así:

```text
propietario/repositorio
```

Ejemplo:

```text
nayib/MVP
```

Para publicar una actualización:

1. Compila el nuevo `MVP-Setup.exe`.
2. Crea una Release en GitHub.
3. Usa una etiqueta superior a la versión actual, por ejemplo `v1.2.0`.
4. Adjunta el instalador con `Setup` o `Installer` en el nombre.

MVP consulta la release más reciente. Si encuentra una versión superior,
descarga el instalador temporalmente y lo abre.

## Recuperar contraseña

En el login pulsa:

```text
¿Olvidaste tu contraseña?
```

MVP solicita el correo y Supabase envía el enlace de recuperación.

Revisa en Supabase:

```text
Authentication
→ URL Configuration
→ Site URL
```

La recuperación de contraseña requiere una URL válida donde Supabase pueda
completar el flujo.

Dentro de la aplicación también está disponible:

```text
Configuración
→ Cambiar contraseña
```

## Contraseña maestra de Vault

La contraseña de la cuenta de Supabase sí puede cambiarse o recuperarse.

La contraseña maestra utilizada para cifrar un elemento de Vault no puede
recuperarse. MVP no la almacena; esta propiedad evita que alguien pueda
descifrar los secretos sin conocerla.

## Sincronización completa

Se sincronizan mediante Supabase:

- Scripts.
- Favoritos.
- Documentación.
- Workspaces.
- Elementos cifrados de Vault.

La configuración del equipo, la API Key de OpenAI y la Publishable Key se
mantienen localmente mediante AppData y Windows Credential Manager.

## Crear el instalador

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.\make-installer.ps1
```

El resultado aparecerá en:

```text
installer\MVP-Setup.exe
```
