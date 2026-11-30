from sqlalchemy import MetaData
from sqlalchemy.orm import DeclarativeBase


# Consistent naming convention for database constraints and indexes.
NAMING_CONVENTION = {
    "ix": "ix_%(column_0_label)s",
    "uq": "uq_%(table_name)s_%(column_0_name)s",
    "fk": "fk_%(table_name)s_%(column_0_name)s_%(referred_table_name)s",
    "pk": "pk_%(table_name)s",
}


class Base(DeclarativeBase):
    """
    Base class for all SQLAlchemy ORM models.

    All database models will inherit from this class.
    """

    metadata = MetaData(naming_convention=NAMING_CONVENTION)
