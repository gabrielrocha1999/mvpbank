from fastapi import FastAPI, Depends, HTTPException
from app.db.database import engine, Base, get_db, AsyncSession
from fastapi.middleware.cors import CORSMiddleware
from app.schemas.schemauser import UserResponse, UserCreate
from sqlalchemy import select
from app.models.user import User

app = FastAPI()

#Config Cors

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"], #Aceita qualquer origem
    allow_credentials=True,
    allow_methods=["*"], #Aceita todos os métodos HTTP
    allow_headers=["*"], #Aceita todos os cabeçalhos
)

#Conecta Ao banco de dados e cria as tabelas se não existirem
@app.on_event("startup")
async def on_startup():
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)


@app.get("/")
async def root():
    return {"message": "API rodando 🚀"}

#Cria a conta do usuário
@app.post("/user-create", response_model=UserResponse)
async def create_user(
    user: UserCreate,
    db: AsyncSession = Depends(get_db)
):
    # Verifica se email já existe
    result = await db.execute(
        select(User).where(User.email == user.email)
    )
    existing_user = result.scalar_one_or_none()

    if existing_user:
        raise HTTPException(status_code=400, detail="Email já cadastrado")

    # Cria novo usuário
    new_user = User(
        name=user.name,
        email=user.email
    )

    # Adiciona e salva no banco
    db.add(new_user)
    await db.commit()
    await db.refresh(new_user)

    return new_user


#Consulta os usuarios
@app.get("/users", response_model=list[UserResponse])
async def get_users(db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(User))
    users = result.scalars().all()
    return users