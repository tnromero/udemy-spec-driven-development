from __future__ import annotations

import re
from functools import lru_cache
from typing import Any, Mapping
import os

import pandas as pd
import streamlit as st
from dotenv import load_dotenv
from sqlalchemy import create_engine, text
from sqlalchemy.engine import Engine
from sqlalchemy.engine.url import URL


load_dotenv()


def _get_config_value(key: str) -> str:
    try:
        value = st.secrets[key] if key in st.secrets else None
        if value:
            return str(value)
    except Exception:
        value = None

    value = os.getenv(key)
    if not value:
        raise RuntimeError(
            "A configuracao do banco de dados esta incompleta."
        )
    return value


@lru_cache(maxsize=1)
def get_engine() -> Engine:
    host = _get_config_value("DB_HOST")
    port = _get_config_value("DB_PORT")
    database = _get_config_value("DB_NAME")
    user = _get_config_value("DB_USER")
    password = _get_config_value("DB_PASSWORD")

    connection_url = URL.create(
        "postgresql+psycopg2",
        username=user,
        password=password,
        host=host,
        port=int(port),
        database=database,
    )
    return create_engine(
        connection_url,
        connect_args={"options": "-c default_transaction_read_only=on"},
        pool_pre_ping=True,
    )


_FORBIDDEN_STATEMENTS = re.compile(
    r"\b(INSERT|UPDATE|DELETE|MERGE|CREATE|ALTER|DROP|TRUNCATE|"
    r"GRANT|REVOKE|CALL|COPY|DO|EXECUTE|VACUUM|REINDEX|CLUSTER)\b",
    re.IGNORECASE,
)


def _strip_comments_and_literals(query: str) -> str:
    query = re.sub(r"--[^\n]*", " ", query)
    query = re.sub(r"/\*.*?\*/", " ", query, flags=re.DOTALL)
    query = re.sub(r"'(?:''|[^'])*'", " '' ", query)
    query = re.sub(r'"(?:[^"]|"")*"', ' "" ', query)
    return query


def validate_read_query(query: str) -> None:
    cleaned = _strip_comments_and_literals(query).strip()
    if not cleaned:
        raise ValueError("A consulta nao pode estar vazia.")

    if ";" in cleaned:
        raise ValueError("Consultas multiplas nao sao permitidas.")

    if not re.match(r"^\s*(SELECT|WITH)\b", cleaned, re.IGNORECASE):
        raise ValueError("Apenas consultas de leitura sao permitidas.")

    if _FORBIDDEN_STATEMENTS.search(cleaned):
        raise ValueError("A consulta contem uma instrucao de escrita.")


def execute_read_query(
    query: str,
    params: Mapping[str, Any] | None = None,
) -> pd.DataFrame:
    validate_read_query(query)
    try:
        return pd.read_sql(text(query), get_engine(), params=params)
    except Exception as exc:
        raise RuntimeError(
            "Nao foi possivel consultar os dados no momento."
        ) from exc


def friendly_database_error(exc: Exception) -> str:
    if isinstance(exc, RuntimeError):
        return str(exc)
    return "Nao foi possivel conectar ao banco de dados no momento."
