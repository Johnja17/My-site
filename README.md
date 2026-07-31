# Organizador de Archivos

Aplicación de escritorio con interfaz gráfica (Tkinter) para organizar los
archivos de una carpeta automáticamente, ya sea por **tipo de archivo**,
por **tamaño**, o por ambos a la vez.

## Requisitos

- Python 3.9 o superior.
- Tkinter (incluido en la instalación estándar de Python en Windows y macOS).
  En Linux puede requerir instalarlo aparte:

  ```bash
  sudo apt install python3-tk   # Debian/Ubuntu
  ```

No se necesitan librerías externas.

## Uso

```bash
python main.py
```

1. Haz clic en **Seleccionar carpeta...** y elige la carpeta que quieres
   organizar (por ejemplo, tu carpeta de Descargas).
2. Marca si quieres organizar **por tipo de archivo**, **por tamaño**, o
   ambos.
3. Si organizas por tamaño, ajusta los umbrales (en MB) que separan
   archivos Pequeños / Medianos / Grandes.
4. Activa **Simular sin mover archivos** si primero quieres ver una vista
   previa de los cambios sin moverlos de verdad.
5. Haz clic en **Organizar**.

Los archivos se mueven a subcarpetas dentro de la misma carpeta
seleccionada, por ejemplo:

```
Descargas/
├── Imágenes/
│   ├── Pequeños/
│   └── Grandes/
├── Documentos/
│   └── Medianos/
└── Videos/
    └── Grandes/
```

Si ya existe un archivo con el mismo nombre en el destino, se renombra
automáticamente (`archivo (1).jpg`) para no sobrescribirlo. Los archivos
ocultos (que empiezan con `.`) se ignoran.

## Categorías por tipo

Imágenes, Documentos, Videos, Audio, Comprimidos, Código, Ejecutables y
Otros (para extensiones no reconocidas). La lista completa de extensiones
está en `file_organizer/core.py`.

## Pruebas

```bash
pip install pytest
pytest
```
