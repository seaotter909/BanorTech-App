"""
Sistema de Autenticación para Banorte Finanzas
Maneja login, registro y gestión de perfiles separados para usuarios y empresas
"""

from fastapi import FastAPI, HTTPException, Depends
from fastapi.middleware.cors import CORSMiddleware
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from pydantic import BaseModel, EmailStr, validator
from typing import Optional, Dict, List
import hashlib
import secrets
import json
import os
from datetime import datetime, timedelta

app = FastAPI(title="Banorte Auth Server")

# Configurar CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

security = HTTPBearer()

# ============================================================================
# MODELOS DE DATOS
# ============================================================================

class RegistroUsuario(BaseModel):
    username: str
    password: str
    email: EmailStr
    nombre_completo: str
    tipo_cuenta: str  # "personal" o "empresa"
    
    @validator('tipo_cuenta')
    def validar_tipo_cuenta(cls, v):
        if v not in ['personal', 'empresa']:
            raise ValueError('tipo_cuenta debe ser "personal" o "empresa"')
        return v
    
    @validator('username')
    def validar_username(cls, v):
        if len(v) < 3:
            raise ValueError('El username debe tener al menos 3 caracteres')
        return v
    
    @validator('password')
    def validar_password(cls, v):
        if len(v) < 6:
            raise ValueError('La contraseña debe tener al menos 6 caracteres')
        return v

class LoginRequest(BaseModel):
    username: str
    password: str
    recordar_sesion: bool = False

class CambioPasswordRequest(BaseModel):
    password_actual: str
    password_nueva: str

class PerfilUsuario(BaseModel):
    username: str
    email: str
    nombre_completo: str
    tipo_cuenta: str
    id_usuario: Optional[int] = None
    empresa_id: Optional[str] = None
    fecha_registro: str
    ultimo_acceso: Optional[str] = None

# ============================================================================
# BASE DE DATOS SIMULADA (JSON)
# ============================================================================

USUARIOS_DB_FILE = "usuarios_db.json"
SESIONES_DB_FILE = "sesiones_db.json"

def cargar_usuarios() -> Dict:
    """Carga la base de datos de usuarios desde JSON"""
    if os.path.exists(USUARIOS_DB_FILE):
        with open(USUARIOS_DB_FILE, 'r', encoding='utf-8') as f:
            return json.load(f)
    return {}

def guardar_usuarios(usuarios: Dict):
    """Guarda la base de datos de usuarios en JSON"""
    with open(USUARIOS_DB_FILE, 'w', encoding='utf-8') as f:
        json.dump(usuarios, f, indent=2, ensure_ascii=False)

def cargar_sesiones() -> Dict:
    """Carga las sesiones activas"""
    if os.path.exists(SESIONES_DB_FILE):
        with open(SESIONES_DB_FILE, 'r', encoding='utf-8') as f:
            return json.load(f)
    return {}

def guardar_sesiones(sesiones: Dict):
    """Guarda las sesiones activas"""
    with open(SESIONES_DB_FILE, 'w', encoding='utf-8') as f:
        json.dump(sesiones, f, indent=2, ensure_ascii=False)

# ============================================================================
# FUNCIONES DE SEGURIDAD
# ============================================================================

def hash_password(password: str) -> str:
    """Hashea una contraseña usando SHA256"""
    return hashlib.sha256(password.encode()).hexdigest()

def generar_token() -> str:
    """Genera un token de sesión único"""
    return secrets.token_urlsafe(32)

def verificar_token(credentials: HTTPAuthorizationCredentials = Depends(security)) -> Dict:
    """Verifica que el token sea válido y retorna el usuario"""
    token = credentials.credentials
    sesiones = cargar_sesiones()
    
    if token not in sesiones:
        raise HTTPException(status_code=401, detail="Token inválido o expirado")
    
    sesion = sesiones[token]
    
    # Verificar expiración (solo si no es sesión recordada)
    if not sesion.get('recordar_sesion', False):
        fecha_expiracion = datetime.fromisoformat(sesion['expira_en'])
        if datetime.now() > fecha_expiracion:
            del sesiones[token]
            guardar_sesiones(sesiones)
            raise HTTPException(status_code=401, detail="Sesión expirada")
    
    return sesion

def asignar_id_usuario(tipo_cuenta: str) -> tuple:
    """Asigna un ID único según el tipo de cuenta"""
    usuarios = cargar_usuarios()
    
    if tipo_cuenta == "personal":
        # Encontrar el próximo id_usuario disponible
        ids_usados = [u['id_usuario'] for u in usuarios.values() if u.get('id_usuario')]
        nuevo_id = max(ids_usados) + 1 if ids_usados else 1
        return (nuevo_id, None)
    else:  # empresa
        # Encontrar el próximo empresa_id disponible (formato E001, E002, etc.)
        ids_usados = [u['empresa_id'] for u in usuarios.values() if u.get('empresa_id')]
        if ids_usados:
            numeros = [int(id[1:]) for id in ids_usados if id and id.startswith('E')]
            siguiente_num = max(numeros) + 1 if numeros else 1
        else:
            siguiente_num = 1
        nueva_empresa_id = f"E{siguiente_num:03d}"
        return (None, nueva_empresa_id)

# ============================================================================
# ENDPOINTS DE AUTENTICACIÓN
# ============================================================================

@app.post("/register")
def registrar_usuario(registro: RegistroUsuario):
    """Registra un nuevo usuario o empresa"""
    usuarios = cargar_usuarios()
    
    # Verificar que el username no exista
    if registro.username in usuarios:
        raise HTTPException(status_code=400, detail="El username ya existe")
    
    # Verificar que el email no exista
    for usuario in usuarios.values():
        if usuario['email'] == registro.email:
            raise HTTPException(status_code=400, detail="El email ya está registrado")
    
    # Asignar ID según tipo de cuenta
    id_usuario, empresa_id = asignar_id_usuario(registro.tipo_cuenta)
    
    # Crear nuevo usuario
    nuevo_usuario = {
        "username": registro.username,
        "password_hash": hash_password(registro.password),
        "email": registro.email,
        "nombre_completo": registro.nombre_completo,
        "tipo_cuenta": registro.tipo_cuenta,
        "id_usuario": id_usuario,
        "empresa_id": empresa_id,
        "fecha_registro": datetime.now().isoformat(),
        "ultimo_acceso": None
    }
    
    usuarios[registro.username] = nuevo_usuario
    guardar_usuarios(usuarios)
    
    return {
        "status": "success",
        "message": "Usuario registrado exitosamente",
        "perfil": {
            "username": registro.username,
            "email": registro.email,
            "nombre_completo": registro.nombre_completo,
            "tipo_cuenta": registro.tipo_cuenta,
            "id_usuario": id_usuario,
            "empresa_id": empresa_id
        }
    }

@app.post("/login")
def iniciar_sesion(login: LoginRequest):
    """Inicia sesión y retorna un token"""
    usuarios = cargar_usuarios()
    
    # Verificar credenciales
    if login.username not in usuarios:
        raise HTTPException(status_code=401, detail="Credenciales inválidas")
    
    usuario = usuarios[login.username]
    password_hash = hash_password(login.password)
    
    if usuario['password_hash'] != password_hash:
        raise HTTPException(status_code=401, detail="Credenciales inválidas")
    
    # Actualizar último acceso
    usuario['ultimo_acceso'] = datetime.now().isoformat()
    usuarios[login.username] = usuario
    guardar_usuarios(usuarios)
    
    # Crear sesión
    token = generar_token()
    sesiones = cargar_sesiones()
    
    expiracion = datetime.now() + timedelta(days=30 if login.recordar_sesion else 1)
    
    sesiones[token] = {
        "username": login.username,
        "tipo_cuenta": usuario['tipo_cuenta'],
        "id_usuario": usuario.get('id_usuario'),
        "empresa_id": usuario.get('empresa_id'),
        "recordar_sesion": login.recordar_sesion,
        "expira_en": expiracion.isoformat(),
        "creado_en": datetime.now().isoformat()
    }
    
    guardar_sesiones(sesiones)
    
    return {
        "status": "success",
        "token": token,
        "perfil": {
            "username": usuario['username'],
            "email": usuario['email'],
            "nombre_completo": usuario['nombre_completo'],
            "tipo_cuenta": usuario['tipo_cuenta'],
            "id_usuario": usuario.get('id_usuario'),
            "empresa_id": usuario.get('empresa_id')
        }
    }

@app.post("/logout")
def cerrar_sesion(sesion: Dict = Depends(verificar_token)):
    """Cierra la sesión actual"""
    sesiones = cargar_sesiones()
    
    # Encontrar y eliminar el token
    token_a_eliminar = None
    for token, datos in sesiones.items():
        if datos['username'] == sesion['username']:
            token_a_eliminar = token
            break
    
    if token_a_eliminar:
        del sesiones[token_a_eliminar]
        guardar_sesiones(sesiones)
    
    return {"status": "success", "message": "Sesión cerrada"}

@app.get("/perfil")
def obtener_perfil(sesion: Dict = Depends(verificar_token)):
    """Obtiene el perfil del usuario autenticado"""
    usuarios = cargar_usuarios()
    usuario = usuarios.get(sesion['username'])
    
    if not usuario:
        raise HTTPException(status_code=404, detail="Usuario no encontrado")
    
    return {
        "status": "success",
        "perfil": {
            "username": usuario['username'],
            "email": usuario['email'],
            "nombre_completo": usuario['nombre_completo'],
            "tipo_cuenta": usuario['tipo_cuenta'],
            "id_usuario": usuario.get('id_usuario'),
            "empresa_id": usuario.get('empresa_id'),
            "fecha_registro": usuario['fecha_registro'],
            "ultimo_acceso": usuario.get('ultimo_acceso')
        }
    }

@app.put("/perfil/password")
def cambiar_password(
    cambio: CambioPasswordRequest,
    sesion: Dict = Depends(verificar_token)
):
    """Cambia la contraseña del usuario"""
    usuarios = cargar_usuarios()
    usuario = usuarios[sesion['username']]
    
    # Verificar contraseña actual
    if usuario['password_hash'] != hash_password(cambio.password_actual):
        raise HTTPException(status_code=401, detail="Contraseña actual incorrecta")
    
    # Actualizar contraseña
    usuario['password_hash'] = hash_password(cambio.password_nueva)
    usuarios[sesion['username']] = usuario
    guardar_usuarios(usuarios)
    
    return {"status": "success", "message": "Contraseña actualizada"}

@app.get("/verificar-token")
def verificar_token_endpoint(sesion: Dict = Depends(verificar_token)):
    """Verifica si un token es válido"""
    return {
        "status": "valid",
        "tipo_cuenta": sesion['tipo_cuenta'],
        "id_usuario": sesion.get('id_usuario'),
        "empresa_id": sesion.get('empresa_id')
    }

@app.get("/")
def root():
    """Endpoint raíz"""
    return {
        "service": "Banorte Auth Server",
        "status": "running",
        "endpoints": {
            "register": "/register",
            "login": "/login",
            "logout": "/logout",
            "perfil": "/perfil",
            "cambiar_password": "/perfil/password",
            "verificar_token": "/verificar-token"
        }
    }

# ============================================================================
# INICIALIZACIÓN
# ============================================================================

def inicializar_usuarios_demo():
    """Crea usuarios de demostración si no existen"""
    usuarios = cargar_usuarios()
    
    if not usuarios:
        print("📝 Creando usuarios de demostración...")
        
        # Usuario personal demo
        usuarios["demo_personal"] = {
            "username": "demo_personal",
            "password_hash": hash_password("123456"),
            "email": "personal@banorte.com",
            "nombre_completo": "Usuario Demo Personal",
            "tipo_cuenta": "personal",
            "id_usuario": 1,
            "empresa_id": None,
            "fecha_registro": datetime.now().isoformat(),
            "ultimo_acceso": None
        }
        
        # Usuario empresa demo
        usuarios["demo_empresa"] = {
            "username": "demo_empresa",
            "password_hash": hash_password("123456"),
            "email": "empresa@banorte.com",
            "nombre_completo": "Empresa Demo S.A.",
            "tipo_cuenta": "empresa",
            "id_usuario": None,
            "empresa_id": "E016",
            "fecha_registro": datetime.now().isoformat(),
            "ultimo_acceso": None
        }
        
        guardar_usuarios(usuarios)
        print("✅ Usuarios demo creados:")
        print("   Personal: demo_personal / 123456")
        print("   Empresa: demo_empresa / 123456")

if __name__ == "__main__":
    print("🔐 Iniciando Servidor de Autenticación Banorte...")
    inicializar_usuarios_demo()
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8001)
