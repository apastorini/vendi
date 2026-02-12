"""
Ejemplos prácticos de uso de los modelos y repositorios.
"""

# ============================================================================
# EJEMPLO 1: REGISTRO CON EMAIL Y PASSWORD
# ============================================================================

from uuid import uuid4
from app.database import SessionLocal
from app.models import User, Tenant, user_tenant_association
from app.repositories import UserRepository, TenantRepository
from sqlalchemy import insert

def ejemplo_registro_email():
    """Registrar nuevo usuario con email y password."""
    db = SessionLocal()
    
    try:
        # Crear repositorio
        user_repo = UserRepository(db, User)
        
        # Verificar que el email no exista
        if user_repo.email_exists("juan@example.com"):
            print("❌ Email ya existe")
            return
        
        # Crear usuario con password hasheado automáticamente
        user = user_repo.create_with_password(
            email="juan@example.com",
            password="miContraseña123",
            first_name="Juan",
            last_name="Pérez",
            preferred_language="es",
            timezone="America/Argentina/Buenos_Aires"
        )
        
        print(f"✅ Usuario creado: {user.id} - {user.email}")
        
        # Crear tenant (emprendimiento)
        tenant_repo = TenantRepository(db, Tenant)
        tenant = tenant_repo.create(
            Tenant(
                name="Mi Tienda Online",
                slug="mi-tienda",
                description="Venta de ropa",
                subscription_tier="pro",
                max_users=10
            )
        )
        
        print(f"✅ Tenant creado: {tenant.id} - {tenant.name}")
        
        # Asociar usuario al tenant con rol ADMIN
        stmt = insert(user_tenant_association).values(
            user_id=user.id,
            tenant_id=tenant.id,
            role="admin"  # o usar UserRole.ADMIN.value
        )
        db.execute(stmt)
        db.commit()
        
        print(f"✅ Usuario asociado al tenant con rol ADMIN")
        
    finally:
        db.close()


# ============================================================================
# EJEMPLO 2: LOGIN CON EMAIL Y PASSWORD
# ============================================================================

from app.utils import verify_password, create_access_token, create_refresh_token

def ejemplo_login():
    """Autenticar usuario y generar tokens."""
    db = SessionLocal()
    
    try:
        user_repo = UserRepository(db, User)
        
        # Buscar usuario por email
        user = user_repo.get_by_email("juan@example.com")
        if not user:
            print("❌ Usuario no encontrado")
            return
        
        # Verificar contraseña
        if not user_repo.verify_password(user, "miContraseña123"):
            print("❌ Contraseña incorrecta")
            return
        
        print(f"✅ Autenticación exitosa: {user.email}")
        
        # Obtener primer tenant del usuario
        tenant = user.tenants[0] if user.tenants else None
        if not tenant:
            print("❌ Usuario no tiene tenants asignados")
            return
        
        # Obtener rol del usuario en el tenant
        from app.models import UserRole
        # Aquí deberías obtener el rol de la tabla user_tenant
        role = UserRole.ADMIN
        
        # Generar tokens
        access_token = create_access_token(
            user_id=user.id,
            tenant_id=tenant.id,
            email=user.email,
            role=role
        )
        
        refresh_token = create_refresh_token(
            user_id=user.id,
            tenant_id=tenant.id
        )
        
        print(f"✅ Access Token: {access_token[:50]}...")
        print(f"✅ Refresh Token: {refresh_token[:50]}...")
        
        return {
            "access_token": access_token,
            "refresh_token": refresh_token,
            "user": user,
            "tenant": tenant
        }
        
    finally:
        db.close()


# ============================================================================
# EJEMPLO 3: REGISTRO CON GOOGLE OAUTH
# ============================================================================

from app.models import AuthProviderType

def ejemplo_registro_google():
    """Registrar nuevo usuario desde Google OAuth."""
    db = SessionLocal()
    
    try:
        user_repo = UserRepository(db, User)
        
        # Simular datos de Google
        google_user_id = "108234857329734..."
        email = "juan@gmail.com"
        first_name = "Juan"
        
        # Verificar si usuario ya existe
        existing_user = user_repo.get_by_email(email)
        if existing_user:
            print(f"✅ Usuario {email} ya existe")
            return existing_user
        
        # Crear usuario sin password (OAuth)
        user = user_repo.create_oauth_user(
            email=email,
            provider=AuthProviderType.GOOGLE,
            provider_user_id=google_user_id,
            first_name=first_name,
            is_email_verified=True  # Google verifica el email
        )
        
        print(f"✅ Usuario registrado con Google: {user.id} - {user.email}")
        
        # El AuthProvider se crea automáticamente en create_oauth_user()
        print(f"✅ AuthProvider Google creado como primario")
        
        return user
        
    finally:
        db.close()


# ============================================================================
# EJEMPLO 4: AGREGAR SEGUNDO PROVEEDOR OAUTH (FACEBOOK)
# ============================================================================

from app.models import AuthProvider

def ejemplo_agregar_facebook(user_id):
    """Vincular cuenta de Facebook a usuario existente."""
    db = SessionLocal()
    
    try:
        user_repo = UserRepository(db, User)
        user = user_repo.get_by_id(user_id)
        
        if not user:
            print("❌ Usuario no encontrado")
            return
        
        # Agregar proveedor Facebook
        facebook_provider = AuthProvider(
            user_id=user.id,
            provider=AuthProviderType.FACEBOOK,
            provider_user_id="123456789...",
            provider_email=user.email,
            is_primary=False  # No es el primario
        )
        
        db.add(facebook_provider)
        db.commit()
        
        print(f"✅ Proveedor Facebook agregado a usuario {user.email}")
        print(f"✅ Proveedores activos: {len(user.auth_providers)}")
        
    finally:
        db.close()


# ============================================================================
# EJEMPLO 5: PASSWORD RESET
# ============================================================================

from app.models import PasswordReset
from datetime import datetime, timedelta
import secrets

def ejemplo_password_reset():
    """Crear y validar token de password reset."""
    db = SessionLocal()
    
    try:
        user_repo = UserRepository(db, User)
        user = user_repo.get_by_email("juan@example.com")
        
        if not user:
            print("❌ Usuario no encontrado")
            return
        
        # 1. Crear token de reset
        reset_token = PasswordReset(
            user_id=user.id,
            token=secrets.token_urlsafe(32),
            expires_at=datetime.utcnow() + timedelta(hours=24),
            is_used=False
        )
        
        db.add(reset_token)
        db.commit()
        
        print(f"✅ Token de reset creado")
        print(f"   Token: {reset_token.token}")
        print(f"   Expira en: {reset_token.expires_at}")
        
        # 2. Validar token
        is_valid = reset_token.is_valid()
        print(f"✅ Token válido: {is_valid}")
        
        # 3. Usar token para cambiar contraseña
        if is_valid:
            from app.utils import hash_password
            user.password_hash = hash_password("nuevaContraseña123")
            reset_token.is_used = True
            reset_token.used_at = datetime.utcnow()
            db.commit()
            print(f"✅ Contraseña actualizada")
        
    finally:
        db.close()


# ============================================================================
# EJEMPLO 6: MULTITENANCY - OBTENER DATOS POR TENANT
# ============================================================================

from app.models import apply_tenant_filter

def ejemplo_multitenancy():
    """Consultar datos con aislamiento por tenant."""
    db = SessionLocal()
    
    try:
        tenant_repo = TenantRepository(db, Tenant)
        user_repo = UserRepository(db, User)
        
        # Obtener primer tenant del usuario juan
        user = user_repo.get_by_email("juan@example.com")
        if not user or not user.tenants:
            print("❌ Usuario sin tenants")
            return
        
        tenant = user.tenants[0]
        print(f"✅ Tenant actual: {tenant.name} ({tenant.id})")
        
        # Listar usuarios del tenant (con filtro)
        users_in_tenant = user_repo.list_by_tenant(tenant.id)
        print(f"✅ Usuarios en tenant: {len(users_in_tenant)}")
        for u in users_in_tenant:
            print(f"   - {u.email} ({u.first_name} {u.last_name})")
        
        # Listar tenants del usuario
        tenant_repo = TenantRepository(db, Tenant)
        user_tenants = tenant_repo.list_by_user(user.id)
        print(f"✅ Tenants del usuario: {len(user_tenants)}")
        for t in user_tenants:
            print(f"   - {t.name} (slug: {t.slug})")
        
    finally:
        db.close()


# ============================================================================
# EJEMPLO 7: VERIFICACION DE EMAIL
# ============================================================================

from app.models import EmailVerification

def ejemplo_email_verification():
    """Crear y validar token de verificación de email."""
    db = SessionLocal()
    
    try:
        user_repo = UserRepository(db, User)
        user = user_repo.get_by_email("nuevo@example.com")
        
        if not user:
            print("❌ Usuario no encontrado")
            return
        
        # 1. Crear token de verificación
        verify_token = EmailVerification(
            user_id=user.id,
            email=user.email,
            token=secrets.token_urlsafe(32),
            expires_at=datetime.utcnow() + timedelta(days=7),
            is_used=False
        )
        
        db.add(verify_token)
        db.commit()
        
        print(f"✅ Token de verificación creado")
        print(f"   Enviar enlace: https://app.com/verify?token={verify_token.token}")
        
        # 2. Validar token cuando usuario hace click
        is_valid = verify_token.is_valid()
        if is_valid:
            user.is_email_verified = True
            user.email_verified_at = datetime.utcnow()
            verify_token.is_used = True
            verify_token.verified_at = datetime.utcnow()
            db.commit()
            print(f"✅ Email verificado")
        
    finally:
        db.close()


# ============================================================================
# EJEMPLO 8: CAMBIAR CONTRASEÑA
# ============================================================================

def ejemplo_cambiar_password():
    """Cambiar password de usuario verificando el actual."""
    db = SessionLocal()
    
    try:
        user_repo = UserRepository(db, User)
        user = user_repo.get_by_email("juan@example.com")
        
        if not user:
            print("❌ Usuario no encontrado")
            return
        
        # Verificar contraseña actual
        if not user_repo.verify_password(user, "miContraseña123"):
            print("❌ Contraseña actual incorrecta")
            return
        
        # Actualizar contraseña
        from app.utils import hash_password
        user.password_hash = hash_password("nuevaContraseña456")
        db.commit()
        
        print(f"✅ Contraseña actualizada")
        
    finally:
        db.close()


# ============================================================================
# EJEMPLO 9: SOFT DELETE (DESACTIVAR USUARIO)
# ============================================================================

def ejemplo_soft_delete():
    """Desactivar usuario (soft delete)."""
    db = SessionLocal()
    
    try:
        user_repo = UserRepository(db, User)
        user = user_repo.get_by_email("juan@example.com")
        
        if not user:
            print("❌ Usuario no encontrado")
            return
        
        # Soft delete
        success = user_repo.soft_delete(user.id)
        if success:
            print(f"✅ Usuario desactivado")
        
        # Verificar que no aparece en listados activos
        active_users = user_repo.list_active()
        emails = [u.email for u in active_users]
        print(f"✅ Usuarios activos: {emails}")
        
    finally:
        db.close()


# ============================================================================
# EJECUTAR EJEMPLOS
# ============================================================================

if __name__ == "__main__":
    print("=== EJEMPLOS DE USO DEL SERVICIO IDENTITY ===\n")
    
    # Descomentar el ejemplo que quieras ejecutar:
    # ejemplo_registro_email()
    # ejemplo_login()
    # ejemplo_registro_google()
    # ejemplo_password_reset()
    # ejemplo_multitenancy()
    # ejemplo_email_verification()
    # ejemplo_cambiar_password()
    # ejemplo_soft_delete()
    
    print("\n✅ Ejemplos disponibles - descomenta el que quieras ejecutar")
