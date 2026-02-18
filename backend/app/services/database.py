import asyncpg
from typing import Optional, List
from datetime import datetime, timedelta
import bcrypt
from jose import jwt
import logging

from app.core.config import settings
from app.models.schemas import UserCreate, UserLogin, UserResponse, UserInDB, UserRole, StockRecommendation

logger = logging.getLogger(__name__)


class DatabaseService:
    """Servizio per la gestione del database PostgreSQL"""
    
    def __init__(self):
        self.pool: Optional[asyncpg.Pool] = None
    
    async def connect(self):
        """Connessione al database"""
        try:
            self.pool = await asyncpg.create_pool(
                host=settings.database_host,
                port=settings.database_port,
                database=settings.database_name,
                user=settings.database_user,
                password=settings.database_password,
                min_size=2,
                max_size=10
            )
            logger.info("Connessione al database stabilita")
        except Exception as e:
            logger.error(f"Errore connessione database: {e}")
            raise
    
    async def disconnect(self):
        """Disconnessione dal database"""
        if self.pool:
            await self.pool.close()
            logger.info("Connessione al database chiusa")
    
    async def init_db(self):
        """Inizializza il database creando le tabelle"""
        if not self.pool:
            await self.connect()
        
        async with self.pool.acquire() as conn:
            # Tabella users
            await conn.execute("""
                CREATE TABLE IF NOT EXISTS users (
                    id SERIAL PRIMARY KEY,
                    name VARCHAR(100) NOT NULL,
                    email VARCHAR(100) UNIQUE NOT NULL,
                    hashed_password VARCHAR(255) NOT NULL,
                    role VARCHAR(20) DEFAULT 'user',
                    is_active BOOLEAN DEFAULT true,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            """)
            
            # Tabella sp500_recommendations
            await conn.execute("""
                CREATE TABLE IF NOT EXISTS sp500_recommendations (
                    id SERIAL PRIMARY KEY,
                    symbol VARCHAR(10) NOT NULL,
                    recommendation VARCHAR(50) NOT NULL,
                    overall_score DOUBLE PRECISION NOT NULL,
                    confidence DOUBLE PRECISION NOT NULL,
                    execution_date TIMESTAMP NOT NULL,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    UNIQUE (symbol, execution_date)
                )
            """)

            # Tabella eurostoxx50_recommendations
            await conn.execute("""
                CREATE TABLE IF NOT EXISTS eurostoxx50_recommendations (
                    id SERIAL PRIMARY KEY,
                    symbol VARCHAR(10) NOT NULL,
                    recommendation VARCHAR(50) NOT NULL,
                    overall_score DOUBLE PRECISION NOT NULL,
                    confidence DOUBLE PRECISION NOT NULL,
                    execution_date TIMESTAMP NOT NULL,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    UNIQUE (symbol, execution_date)
                )
            """)

            # Indice su email
            await conn.execute("""
                CREATE INDEX IF NOT EXISTS idx_users_email ON users(email)
            """)
            
            # Indice su symbol e execution_date per raccomandazioni S&P 500
            await conn.execute("""
                CREATE INDEX IF NOT EXISTS idx_sp500_recommendations_symbol_date ON sp500_recommendations(symbol, execution_date)
            """)
            
            # Indice su symbol e execution_date per raccomandazioni EuroSTOXX 50
            await conn.execute("""
                CREATE INDEX IF NOT EXISTS idx_eurostoxx50_recommendations_symbol_date ON eurostoxx50_recommendations(symbol, execution_date)
            """)
            
            logger.info("Database inizializzato con successo")
    
    def verify_password(self, plain_password: str, hashed_password: str) -> bool:
        """Verifica password"""
        try:
            return bcrypt.checkpw(
                plain_password.encode('utf-8'),
                hashed_password.encode('utf-8')
            )
        except Exception:
            return False
    
    def hash_password(self, password: str) -> str:
        """Hash della password"""
        # Limita a 72 byte (limite bcrypt)
        password_bytes = password.encode('utf-8')[:72]
        salt = bcrypt.gensalt()
        hashed = bcrypt.hashpw(password_bytes, salt)
        return hashed.decode('utf-8')
    
    def create_access_token(self, user_id: int, email: str) -> str:
        """Crea token JWT"""
        payload = {
            "sub": user_id,
            "email": email,
            "exp": datetime.utcnow() + timedelta(minutes=settings.access_token_expire_minutes)
        }
        return jwt.encode(payload, settings.secret_key, algorithm=settings.algorithm)
    
    def decode_token(self, token: str) -> Optional[dict]:
        """Decodifica token JWT"""
        try:
            payload = jwt.decode(token, settings.secret_key, algorithms=[settings.algorithm])
            return payload
        except Exception:
            return None
    
    async def create_user(self, user_data: UserCreate) -> UserResponse:
        """Crea un nuovo utente"""
        if not self.pool:
            await self.connect()
        
        hashed_password = self.hash_password(user_data.password)
        
        async with self.pool.acquire() as conn:
            row = await conn.fetchrow("""
                INSERT INTO users (name, email, hashed_password)
                VALUES ($1, $2, $3)
                RETURNING id, name, email, role, is_active, created_at, updated_at
            """, user_data.name, user_data.email.lower(), hashed_password)
            
            return UserResponse(
                id=row["id"],
                name=row["name"],
                email=row["email"],
                role=UserRole(row["role"]),
                is_active=row["is_active"],
                created_at=row["created_at"],
                updated_at=row["updated_at"]
            )
    
    async def authenticate_user(self, login_data: UserLogin) -> Optional[dict]:
        """Autentica un utente"""
        if not self.pool:
            await self.connect()
        
        async with self.pool.acquire() as conn:
            row = await conn.fetchrow("""
                SELECT id, name, email, hashed_password, role, is_active, created_at, updated_at
                FROM users
                WHERE email = $1 AND is_active = true
            """, login_data.email.lower())
            
            if not row:
                return None
            
            if not self.verify_password(login_data.password, row["hashed_password"]):
                return None
            
            return {
                "id": row["id"],
                "name": row["name"],
                "email": row["email"],
                "role": row["role"],
                "is_active": row["is_active"],
                "created_at": row["created_at"]
            }
    
    async def get_user_by_id(self, user_id: int) -> Optional[UserInDB]:
        """Ottieni utente per ID"""
        if not self.pool:
            await self.connect()
        
        async with self.pool.acquire() as conn:
            row = await conn.fetchrow("""
                SELECT id, name, email, hashed_password, role, is_active, created_at, updated_at
                FROM users
                WHERE id = $1
            """, user_id)
            
            if not row:
                return None
            
            return UserInDB(
                id=row["id"],
                name=row["name"],
                email=row["email"],
                role=UserRole(row["role"]),
                is_active=row["is_active"],
                hashed_password=row["hashed_password"],
                created_at=row["created_at"],
                updated_at=row["updated_at"]
            )
    
    async def get_user_by_email(self, email: str) -> Optional[UserInDB]:
        """Ottieni utente per email"""
        if not self.pool:
            await self.connect()
        
        async with self.pool.acquire() as conn:
            row = await conn.fetchrow("""
                SELECT id, name, email, hashed_password, role, is_active, created_at, updated_at
                FROM users
                WHERE email = $1
            """, email.lower())
            
            if not row:
                return None
            
            return UserInDB(
                id=row["id"],
                name=row["name"],
                email=row["email"],
                role=UserRole(row["role"]),
                is_active=row["is_active"],
                hashed_password=row["hashed_password"],
                created_at=row["created_at"],
                updated_at=row["updated_at"]
            )
    
    async def update_user(self, user_id: int, name: str = None, is_active: bool = None) -> Optional[UserResponse]:
        """Aggiorna utente"""
        if not self.pool:
            await self.connect()
        
        updates = []
        params = []
        param_count = 1
        
        if name is not None:
            updates.append(f"name = ${param_count}")
            params.append(name)
            param_count += 1
        
        if is_active is not None:
            updates.append(f"is_active = ${param_count}")
            params.append(is_active)
            param_count += 1
        
        if not updates:
            return await self.get_user_by_id(user_id)
        
        updates.append("updated_at = CURRENT_TIMESTAMP")
        params.append(user_id)
        
        async with self.pool.acquire() as conn:
            row = await conn.fetchrow(f"""
                UPDATE users SET {', '.join(updates)}
                WHERE id = ${param_count}
                RETURNING id, name, email, role, is_active, created_at, updated_at
            """, *params)
            
            if not row:
                return None
            
            return UserResponse(
                id=row["id"],
                name=row["name"],
                email=row["email"],
                role=UserRole(row["role"]),
                is_active=row["is_active"],
                created_at=row["created_at"],
                updated_at=row["updated_at"]
            )
    
    async def delete_user(self, user_id: int) -> bool:
        """Elimina utente (soft delete - disattiva)"""
        result = await self.update_user(user_id, is_active=False)
        return result is not None
    
    async def save_sp500_recommendations(self, recommendations: List[StockRecommendation], execution_date: datetime):
        """Salva le raccomandazioni S&P 500 nel database"""
        if not self.pool:
            await self.connect()
        
        async with self.pool.acquire() as conn:
            # Delete existing recommendations for the given date to avoid duplicates
            await conn.execute("DELETE FROM sp500_recommendations WHERE execution_date::date = $1::date", execution_date)
            
            for rec in recommendations:
                await conn.execute("""
                    INSERT INTO sp500_recommendations (symbol, recommendation, overall_score, confidence, execution_date)
                    VALUES ($1, $2, $3, $4, $5)
                """, rec.symbol, rec.recommendation, rec.overall_score, rec.confidence, execution_date)
        logger.info(f"Saved {len(recommendations)} S&P 500 recommendations for {execution_date}")

    async def get_sp500_recommendations(self, date: Optional[datetime] = None) -> List[StockRecommendation]:
        """Ottieni le raccomandazioni S&P 500 dal database per una data specifica o l'ultima disponibile"""
        if not self.pool:
            await self.connect()
        
        async with self.pool.acquire() as conn:
            if date:
                rows = await conn.fetch("""
                    SELECT symbol, recommendation, overall_score, confidence, execution_date
                    FROM sp500_recommendations
                    WHERE execution_date::date = $1::date
                    ORDER BY overall_score DESC
                """, date)
            else:
                # Get the latest execution date available
                latest_date_row = await conn.fetchrow("SELECT MAX(execution_date) FROM sp500_recommendations")
                latest_date = latest_date_row[0] if latest_date_row and latest_date_row[0] else None

                if not latest_date:
                    return []

                rows = await conn.fetch("""
                    SELECT symbol, recommendation, overall_score, confidence, execution_date
                    FROM sp500_recommendations
                    WHERE execution_date::date = $1::date
                    ORDER BY overall_score DESC
                """, latest_date)
            
            return [
                StockRecommendation(
                    symbol=row["symbol"],
                    recommendation=row["recommendation"],
                    overall_score=row["overall_score"],
                    confidence=row["confidence"],
                    execution_date=row["execution_date"]
                ) for row in rows
            ]

    async def save_eurostoxx50_recommendations(self, recommendations: List[StockRecommendation], execution_date: datetime):
        """Salva le raccomandazioni EuroSTOXX 50 nel database"""
        if not self.pool:
            await self.connect()
        
        async with self.pool.acquire() as conn:
            # Delete existing recommendations for the given date to avoid duplicates
            await conn.execute("DELETE FROM eurostoxx50_recommendations WHERE execution_date::date = $1::date", execution_date)
            
            for rec in recommendations:
                await conn.execute("""
                    INSERT INTO eurostoxx50_recommendations (symbol, recommendation, overall_score, confidence, execution_date)
                    VALUES ($1, $2, $3, $4, $5)
                """, rec.symbol, rec.recommendation, rec.overall_score, rec.confidence, execution_date)
        logger.info(f"Saved {len(recommendations)} EuroSTOXX 50 recommendations for {execution_date}")

    async def get_eurostoxx50_recommendations(self, date: Optional[datetime] = None) -> List[StockRecommendation]:
        """Ottieni le raccomandazioni EuroSTOXX 50 dal database per una data specifica o l'ultima disponibile"""
        if not self.pool:
            await self.connect()
        
        async with self.pool.acquire() as conn:
            if date:
                rows = await conn.fetch("""
                    SELECT symbol, recommendation, overall_score, confidence, execution_date
                    FROM eurostoxx50_recommendations
                    WHERE execution_date::date = $1::date
                    ORDER BY overall_score DESC
                """, date)
            else:
                # Get the latest execution date available
                latest_date_row = await conn.fetchrow("SELECT MAX(execution_date) FROM eurostoxx50_recommendations")
                latest_date = latest_date_row[0] if latest_date_row and latest_date_row[0] else None

                if not latest_date:
                    return []

                rows = await conn.fetch("""
                    SELECT symbol, recommendation, overall_score, confidence, execution_date
                    FROM eurostoxx50_recommendations
                    WHERE execution_date::date = $1::date
                    ORDER BY overall_score DESC
                """, latest_date)
            
            return [
                StockRecommendation(
                    symbol=row["symbol"],
                    recommendation=row["recommendation"],
                    overall_score=row["overall_score"],
                    confidence=row["confidence"],
                    execution_date=row["execution_date"]
                ) for row in rows
            ]




# Istanza globale del servizio database
db_service = DatabaseService()
