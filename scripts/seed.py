import asyncio
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

import bcrypt
from sqlalchemy import select
from sqlalchemy.ext.asyncio import async_sessionmaker, create_async_engine

import app.models  # noqa: F401
from app.core.config import settings
from app.models.user import User, UserRole


async def main():
    username = input("Username: ").strip()
    nome = input("Nome: ").strip()
    password = input("Senha: ").strip()

    if not username or not nome or not password:
        print("Todos os campos são obrigatórios.")
        sys.exit(1)

    engine = create_async_engine(settings.ASYNC_DATABASE_URL)
    Session = async_sessionmaker(engine, expire_on_commit=False)

    async with Session() as db:
        result = await db.execute(select(User).where(User.username == username))
        if result.scalar_one_or_none():
            print(f"Username '{username}' já existe.")
            sys.exit(1)

        hashed = bcrypt.hashpw(password.encode(), bcrypt.gensalt()).decode()
        admin = User(nome=nome, username=username, password=hashed, role=UserRole.ADMIN)
        db.add(admin)
        await db.commit()
        print(f"Admin '{username}' criado com sucesso.")

    await engine.dispose()


if __name__ == "__main__":
    asyncio.run(main())
