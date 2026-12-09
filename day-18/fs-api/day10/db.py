import os
from datetime import date, datetime
from day13.sla import utcnow
from sqlalchemy import String, ForeignKey, create_engine, event
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, relationship, Session
class Base(DeclarativeBase): pass
class Task(Base):
    __tablename__='tasks'
    id: Mapped[int] = mapped_column(primary_key=True)
    title: Mapped[str] = mapped_column(String(120))
    completed: Mapped[bool] = mapped_column(default=False)
    due_date: Mapped[date | None]
    owner_id: Mapped[int | None] = mapped_column(ForeignKey("users.id"), nullable=True)
class User(Base):
    __tablename__='users'
    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(120))
    email: Mapped[str] = mapped_column(String(200), unique=True)
    password_hash: Mapped[str | None] = mapped_column(String(255), nullable=True)
    role: Mapped[str] = mapped_column(String(20), default="employee", server_default="employee")
    tickets: Mapped[list['Ticket']] = relationship(back_populates='user')
class Ticket(Base):
    __tablename__='tickets'
    id: Mapped[int] = mapped_column(primary_key=True)
    title: Mapped[str] = mapped_column(String(120))
    description: Mapped[str] = mapped_column(String(2000))
    status: Mapped[str] = mapped_column(String(20), default='open', index=True)
    priority: Mapped[str] = mapped_column(String(10), index=True)
    category: Mapped[str] = mapped_column(String(20), default='other', server_default='other')
    user_id: Mapped[int] = mapped_column(ForeignKey('users.id'))
    created_at: Mapped[datetime] = mapped_column(default=utcnow)
    user: Mapped[User] = relationship(back_populates='tickets')
    comments: Mapped[list['Comment']] = relationship(back_populates='ticket', cascade='all, delete-orphan')
class Comment(Base):
    __tablename__='comments'
    id: Mapped[int] = mapped_column(primary_key=True)
    ticket_id: Mapped[int] = mapped_column(ForeignKey('tickets.id'))
    user_id: Mapped[int] = mapped_column(ForeignKey('users.id'))
    body: Mapped[str] = mapped_column(String(1000))
    ticket: Mapped[Ticket] = relationship(back_populates='comments')
def make_engine(url):
    engine = create_engine(url, connect_args={'check_same_thread':False} if url.startswith('sqlite') else {})
    if url.startswith('sqlite'):
        @event.listens_for(engine,'connect')
        def enable_fk(conn, record): conn.execute('PRAGMA foreign_keys=ON')
    return engine
engine=make_engine(os.getenv('DATABASE_URL','sqlite:///day12.db'))
def get_db():
    with Session(engine) as session: yield session
