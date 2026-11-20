"""Cleanup scoped strictly to test-created accounts and their conversations."""
from sqlalchemy import delete, select
from backend.main import Base, engine


def cleanup_test_records(created_users, created_chats):
    if not created_users:
        return
    with engine.begin() as connection:
        membership = Base.metadata.tables["chat_usuarios"]
        chat_ids = set(created_chats) | set(connection.execute(
            select(membership.c.chat_id).where(membership.c.usuario_id.in_(created_users))
        ).scalars())
        for table in reversed(Base.metadata.sorted_tables):
            if table.name == "usuarios":
                connection.execute(delete(table).where(table.c.id.in_(created_users)))
            elif table.name == "chats":
                connection.execute(delete(table).where(table.c.id.in_(chat_ids)))
            elif "chat_id" in table.c:
                connection.execute(delete(table).where(table.c.chat_id.in_(chat_ids)))
            elif "usuario_id" in table.c:
                connection.execute(delete(table).where(table.c.usuario_id.in_(created_users)))
