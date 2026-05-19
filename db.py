import ssl
from urllib.parse import parse_qsl, urlencode, urlsplit, urlunsplit

from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine
from sqlalchemy.orm import declarative_base

from config import settings


def _build_engine_config(database_url: str) -> tuple[str, dict]:
    connect_args = {}

    if database_url.startswith("sqlite"):
        connect_args["check_same_thread"] = False
        return database_url, connect_args

    if database_url.startswith("postgresql"):
        parsed = urlsplit(database_url)
        query = dict(parse_qsl(parsed.query, keep_blank_values=True))
        ssl_mode = query.pop("sslmode", None) or query.pop("ssl", None) or "require"
        if ssl_mode.lower() not in {"disable", "false", "0"}:
            ssl_context = ssl.create_default_context()
            ssl_context.check_hostname = False
            ssl_context.verify_mode = ssl.CERT_NONE
            connect_args["ssl"] = ssl_context
        database_url = urlunsplit(
            (parsed.scheme, parsed.netloc, parsed.path, urlencode(query), parsed.fragment)
        )

    return database_url, connect_args


database_url, connect_args = _build_engine_config(settings.DATABASE_URL)
engine_kwargs = {"echo": False}
if connect_args:
    engine_kwargs["connect_args"] = connect_args

engine = create_async_engine(database_url, **engine_kwargs)

AsyncSessionLocal = async_sessionmaker(
    engine, expire_on_commit=False, class_=AsyncSession
)

Base = declarative_base()


async def get_db():
    async with AsyncSessionLocal() as session:
        yield session
