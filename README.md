# Proyecto Finanzas - iOS App + MCP Server

Sistema de gestión financiera con app iOS (SwiftUI) y servidor backend Python.

## 📚 Documentación

- **[QUICKSTART.md](QUICKSTART.md)** - Guía de inicio rápido (5 minutos)
- **[XCODE_SETUP.md](XCODE_SETUP.md)** - Configuración detallada de Xcode
- **[EXCEL_EXAMPLES.md](EXCEL_EXAMPLES.md)** - Crear archivos de datos de ejemplo

## Estructura del Proyecto

```
proyecto-finanzas/
├── README.md
├── mcp-server/
│   ├── main.py
│   ├── requirements.txt
│   ├── finanzas_personales.xlsx (opcional)
│   └── finanzas_empresa.xlsx (opcional)
└── ios-app/
    └── FinanzasApp/
        ├── FinanzasApp.xcodeproj
        └── FinanzasApp/
            ├── FinanzasAppApp.swift
            ├── Models/
            ├── Services/
            └── Views/
```

## 1. Configuración del Backend (MCP Server)

### Requisitos
- Python 3.8+
- pip

### Instalación

```bash
cd mcp-server
pip install -r requirements.txt
```

### Archivos Excel (Opcional)

El servidor puede funcionar sin archivos Excel. Si quieres datos de ejemplo, crea:

**finanzas_personales.xlsx** con columnas:
- id_usuario (int)
- fecha (YYYY-MM-DD)
- categoria (string)
- descripcion (string)
- monto (float)
- tipo (string: "ingreso" o "gasto")

**finanzas_empresa.xlsx** con columnas:
- empresa_id (int)
- fecha (YYYY-MM-DD)
- tipo (string: "ingreso" o "gasto")
- concepto (string)
- categoria (string)
- monto (float)

### Ejecutar el Servidor

```bash
uvicorn main:app --reload
```

El servidor estará disponible en: `http://127.0.0.1:8000`

Documentación interactiva: `http://127.0.0.1:8000/docs`

### Endpoints Disponibles

#### 1. Análisis Financiero
```bash
# Personal
curl "http://127.0.0.1:8000/analyze?profile=personal&id_usuario=1"

# Empresa
curl "http://127.0.0.1:8000/analyze?profile=empresa&empresa_id=101"
```

Respuesta:
```json
{
  "profile": "personal",
  "id": 1,
  "total_ingresos": 15000.0,
  "total_gastos": 8500.0,
  "balance": 6500.0
}
```

#### 2. Agregar Transacción
```bash
# Personal
curl -X POST "http://127.0.0.1:8000/update-transaction" \
  -H "Content-Type: application/json" \
  -d '{
    "id_usuario": 1,
    "fecha": "2025-10-24",
    "categoria": "restaurantes",
    "descripcion": "comida con amigos",
    "monto": 350,
    "tipo": "gasto"
  }'

# Empresa
curl -X POST "http://127.0.0.1:8000/update-transaction" \
  -H "Content-Type: application/json" \
  -d '{
    "empresa_id": 101,
    "fecha": "2025-10-24",
    "tipo": "gasto",
    "concepto": "campaña digital octubre",
    "categoria": "marketing",
    "monto": 5000
  }'
```

#### 3. Simulación
```bash
curl -X POST "http://127.0.0.1:8000/simulate" \
  -H "Content-Type: application/json" \
  -d '{
    "profile": "personal",
    "id": 1,
    "ingresos_delta_pct": 0.1,
    "gastos_delta_pct": -0.2,
    "months": 3
  }'
```

Respuesta:
```json
{
  "profile": "personal",
  "id": 1,
  "projections": [
    {"month": 1, "ingresos": 5500.0, "gastos": 2266.67, "balance": 3233.33},
    {"month": 2, "ingresos": 5500.0, "gastos": 2266.67, "balance": 3233.33},
    {"month": 3, "ingresos": 5500.0, "gastos": 2266.67, "balance": 3233.33}
  ]
}
```

#### 4. Resumen
```bash
curl "http://127.0.0.1:8000/summary?profile=personal&id_usuario=1"
```

## 2. Configuración de la App iOS

### Requisitos
- macOS con Xcode 14+
- iOS 15+ (target deployment)

### Instalación

1. Abre Xcode
2. Selecciona "Open a project or file"
3. Navega a `ios-app/FinanzasApp/FinanzasApp.xcodeproj`
4. Selecciona un simulador o dispositivo
5. Presiona ⌘R para compilar y ejecutar

### Configuración del Endpoint

Edita `ios-app/FinanzasApp/FinanzasApp/Services/APIService.swift`:

```swift
private let BASE_URL = "http://127.0.0.1:8000"
```

**Nota para dispositivo físico:** Usa la IP de tu Mac en la red local (ej: `http://192.168.1.10:8000`)

### Uso de la App

1. **Pantalla de Bienvenida:** Selecciona "Personal" o "Empresa"
2. **Dashboard:** Visualiza métricas financieras
3. **Agregar Transacción:** Botón "+" para nueva transacción
4. **Simulación:** Botón "Simular" para proyecciones

## 3. Desarrollo y Expansión

### Próximas Funcionalidades
- Integración con LLMs para análisis inteligente
- Persistencia de datos en Excel
- Gráficos y visualizaciones avanzadas
- Autenticación de usuarios
- Sincronización en tiempo real

### Estructura del Código

**Backend:**
- `main.py`: Servidor FastAPI con todos los endpoints
- Datos en memoria usando pandas DataFrames
- Validación básica de entrada

**Frontend:**
- `Models/`: Estructuras de datos (Transaction, Profile)
- `Services/`: Comunicación con API (APIService)
- `Views/`: Interfaces SwiftUI (Dashboard, AddTransaction, etc.)

## Troubleshooting

### El servidor no inicia
- Verifica que todas las dependencias estén instaladas
- Asegúrate de estar en el directorio `mcp-server`

### La app no conecta al servidor
- Verifica que el servidor esté corriendo
- Revisa que `BASE_URL` sea correcto
- Si usas dispositivo físico, usa la IP de tu Mac
- Desactiva firewall temporalmente para pruebas

### Error al cargar Excel
- Los archivos Excel son opcionales
- Verifica que tengan las columnas correctas
- El servidor funciona sin ellos (DataFrames vacíos)

## Licencia

Proyecto de ejemplo para desarrollo.
