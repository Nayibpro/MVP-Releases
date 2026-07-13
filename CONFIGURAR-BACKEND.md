# Configurar el backend integrado

Abre:

```text
app\core\backend_config.py
```

Encontrarás:

```python
SUPABASE_URL = "test1"
SUPABASE_PUBLISHABLE_KEY = "test2"
```

Sustituye:

- `test1` por la **Project URL** de Supabase.
- `test2` por la **Publishable Key** de Supabase.

Ejemplo:

```python
SUPABASE_URL = "https://abcdefgh.supabase.co"
SUPABASE_PUBLISHABLE_KEY = "sb_publishable_xxxxxxxxx"
```

No utilices:

- `service_role`
- Secret Key
- Una clave administrativa

La Publishable Key está destinada al cliente y la seguridad real depende de
las políticas Row Level Security incluidas en `supabase_schema_complete.sql`.

Después guarda el archivo y ejecuta:

```powershell
.\bootstrap.ps1
.\run.ps1
```

Para crear el instalador:

```powershell
.\make-installer.ps1
```
