"""
Repositorio base para operaciones de base de datos.
Implementa patrones CRUD comunes.
"""

from typing import TypeVar, Generic, Type, List, Optional
from uuid import UUID
from sqlalchemy.orm import Session
from sqlalchemy import select

from app.models import BaseModel

T = TypeVar("T", bound=BaseModel)


class BaseRepository(Generic[T]):
    """
    Repositorio base con operaciones CRUD comunes.
    
    Ejemplo de uso:
        class UserRepository(BaseRepository[User]):
            pass
        
        repo = UserRepository(db, User)
        user = repo.get_by_id(user_id)
        users = repo.list(skip=0, limit=10)
    """
    
    def __init__(self, db: Session, model: Type[T]):
        self.db = db
        self.model = model
    
    def get_by_id(self, id: UUID) -> Optional[T]:
        """Obtener por ID primario."""
        return self.db.query(self.model).filter(self.model.id == id).first()
    
    def list(self, skip: int = 0, limit: int = 100) -> List[T]:
        """Listar con paginación."""
        return self.db.query(self.model).offset(skip).limit(limit).all()
    
    def create(self, obj: T) -> T:
        """Crear nuevo registro."""
        self.db.add(obj)
        self.db.commit()
        self.db.refresh(obj)
        return obj
    
    def update(self, id: UUID, **kwargs) -> Optional[T]:
        """Actualizar registro por ID."""
        obj = self.get_by_id(id)
        if not obj:
            return None
        
        for key, value in kwargs.items():
            if hasattr(obj, key):
                setattr(obj, key, value)
        
        self.db.commit()
        self.db.refresh(obj)
        return obj
    
    def delete(self, id: UUID) -> bool:
        """Eliminar registro por ID (hard delete)."""
        obj = self.get_by_id(id)
        if not obj:
            return False
        
        self.db.delete(obj)
        self.db.commit()
        return True
    
    def soft_delete(self, id: UUID) -> bool:
        """Soft delete: marcar como inactivo (si aplica)."""
        if not hasattr(self.model, "is_active"):
            return self.delete(id)
        
        obj = self.get_by_id(id)
        if not obj:
            return False
        
        obj.is_active = False
        self.db.commit()
        return True
    
    def exists(self, id: UUID) -> bool:
        """Verificar si existe."""
        return self.db.query(self.model).filter(self.model.id == id).first() is not None
    
    def count(self) -> int:
        """Contar registros."""
        return self.db.query(self.model).count()
