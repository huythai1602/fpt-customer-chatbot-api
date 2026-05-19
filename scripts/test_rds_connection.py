import asyncio
import os
import ssl
import sys
import socket
from pathlib import Path
from urllib.parse import parse_qsl, urlencode, urlsplit, urlunsplit

from dotenv import load_dotenv
from sqlalchemy import text
from sqlalchemy.ext.asyncio import create_async_engine
from sqlalchemy.exc import SQLAlchemyError

PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT))
load_dotenv(PROJECT_ROOT / ".env")


def get_database_url() -> str:
    database_url = os.getenv("DATABASE_URL")
    if not database_url:
        raise RuntimeError(
            "DATABASE_URL is missing. Add it to .env or export it as an environment variable."
        )
    if database_url.startswith("sqlite"):
        raise RuntimeError(
            "DATABASE_URL points to SQLite. Task 2.3 requires Amazon RDS PostgreSQL."
        )
    if not database_url.startswith("postgresql+asyncpg://"):
        raise RuntimeError(
            "DATABASE_URL must use async SQLAlchemy format: "
            "postgresql+asyncpg://postgres:<PASSWORD>@<rds-endpoint>:5432/fastapi_prod"
        )
    return database_url


def build_engine_config(database_url: str) -> tuple[str, dict]:
    parsed = urlsplit(database_url)
    query = dict(parse_qsl(parsed.query, keep_blank_values=True))
    ssl_mode = query.pop("sslmode", None) or query.pop("ssl", None) or "require"

    connect_args = {"timeout": 30}
    if ssl_mode.lower() not in {"disable", "false", "0"}:
        ssl_context = ssl.create_default_context()
        ssl_context.check_hostname = False
        ssl_context.verify_mode = ssl.CERT_NONE
        connect_args["ssl"] = ssl_context

    normalized_url = urlunsplit(
        (parsed.scheme, parsed.netloc, parsed.path, urlencode(query), parsed.fragment)
    )
    return normalized_url, connect_args


def mask_database_url(database_url: str) -> str:
    parsed = urlsplit(database_url)
    if "@" not in parsed.netloc:
        return database_url

    credentials, host = parsed.netloc.rsplit("@", 1)
    username = credentials.split(":", 1)[0]
    masked_netloc = f"{username}:****@{host}"
    return urlunsplit((parsed.scheme, masked_netloc, parsed.path, parsed.query, parsed.fragment))


async def main() -> None:
    original_database_url = get_database_url()
    database_url, connect_args = build_engine_config(original_database_url)
    engine = create_async_engine(database_url, connect_args=connect_args)

    try:
        async with engine.connect() as connection:
            dialect = connection.engine.dialect.name
            if dialect != "postgresql":
                raise RuntimeError(f"Expected dialect postgresql, got {dialect}")

            result = await connection.execute(text("SELECT version()"))
            version = result.scalar_one()

            print("Database connection: OK")
            print(f"Database URL: {mask_database_url(original_database_url)}")
            print(f"Dialect: {dialect}")
            print(f"SELECT version(): {version}")
    except (TimeoutError, OSError, socket.timeout) as exc:
        print("Database connection: FAILED")
        print(f"Database URL: {mask_database_url(original_database_url)}")
        print("Reason: Cannot reach the RDS endpoint on port 5432.")
        print("Check that the RDS instance is publicly accessible and its security group allows inbound PostgreSQL (5432) from your current public IP.")
        print(f"Raw error: {exc}")
        raise SystemExit(1) from exc
    except SQLAlchemyError as exc:
        print("Database connection: FAILED")
        print(f"Database URL: {mask_database_url(original_database_url)}")
        print(f"Reason: {exc}")
        raise SystemExit(1) from exc
    finally:
        await engine.dispose()


if __name__ == "__main__":
    asyncio.run(main())
