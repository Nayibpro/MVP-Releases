# Crear el instalador final de MVP

## Un solo comando

Abre PowerShell en la carpeta del proyecto y ejecuta:

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.\make-installer.ps1
```

El script hace automáticamente lo siguiente:

1. Comprueba Python.
2. Busca `ISCC.exe` en las ubicaciones comunes y en el Registro.
3. Instala Inno Setup con winget si no está disponible.
4. Crea o reutiliza `.venv`.
5. Instala las dependencias.
6. Genera `dist\MVP\MVP.exe`.
7. Genera `installer\MVP-Setup.exe`.
8. Abre el Explorador y selecciona el instalador final.

## Archivo resultante

```text
installer\MVP-Setup.exe
```

Ejecuta ese archivo para instalar MVP en:

```text
C:\Program Files\MVP
```

La configuración personal se crea en:

```text
%APPDATA%\MVP
```

Las claves se almacenan mediante Windows Credential Manager y no se incluyen
dentro del instalador.
