# MVP — AppData Edition

Aplicación de escritorio para centralizar scripts, documentación,
workspaces, secretos cifrados y análisis opcional con IA.

## Cambio principal

Esta edición ya no usa `.env`.

En el primer inicio aparece un asistente para solicitar:

- Supabase Project URL.
- Supabase Publishable Key.
- OpenAI API Key opcional.
- Modelo de OpenAI.

La configuración no sensible se guarda en:

```text
%APPDATA%\MVP\config.json
```

Las claves se almacenan mediante `keyring`. En Windows se utiliza el
Administrador de credenciales de Windows.

## Instalación para desarrollo

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.\bootstrap.ps1
.\run.ps1
```

En el primer inicio completa el asistente.

## Actualizar configuración

Dentro de MVP:

```text
Configuración
→ Editar configuración
```

Si modificas Supabase, reinicia MVP.

## Crear el ejecutable

```powershell
.\build.ps1
```

El resultado estará en:

```text
dist\MVP\MVP.exe
```

No debes copiar ningún `.env`.

## Crear el instalador

Primero instala Inno Setup:

```powershell
winget install --id JRSoftware.InnoSetup -e
```

Después:

1. Abre `installer.iss` en Inno Setup Compiler.
2. Selecciona `Build > Compile`.
3. El instalador aparecerá en:

```text
installer\MVP-Setup.exe
```

## Datos locales

MVP crea:

```text
%APPDATA%\MVP\
├── config.json
└── logs\
```

Las claves no aparecen dentro de `config.json`.

Puedes revisar las credenciales en Windows desde:

```text
Panel de control
→ Administrador de credenciales
→ Credenciales de Windows
```

Las entradas se guardan bajo el nombre `MVP`.

## Supabase

Ejecuta `supabase_schema_complete.sql` en el SQL Editor de Supabase antes
de usar todos los módulos.

## Seguridad

- La Publishable Key y la API Key de OpenAI se guardan en Windows Credential Manager.
- Vault cifra sus secretos localmente mediante AES-GCM.
- La contraseña maestra de Vault nunca se guarda.
- Si pierdes la contraseña maestra, el secreto de Vault no puede recuperarse.
- La configuración permanece en AppData durante actualizaciones o reinstalaciones.
