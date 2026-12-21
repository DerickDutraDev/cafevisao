import os
from contextlib import contextmanager

import psycopg
from psycopg.rows import dict_row

FIELDS = "id, created_at, species, soil_ph, status, diagnosis, confidence, recommendation"


@contextmanager
def database():
    with psycopg.connect(os.environ["DATABASE_URL"], options=os.getenv("CAFE_PG_OPTIONS", "-c search_path=cafevisao"), row_factory=dict_row) as connection:
        yield connection


def create_analysis(identifier, owner, species, soil_ph, image):
    with database() as db:
        return db.execute(
            f"""insert into analyses (id,owner_id,species,soil_ph,image)
                values (%s,%s,%s,%s,%s) returning {FIELDS}""",
            (identifier, owner, species, soil_ph, image),
        ).fetchone()


def history(owner, offset, limit):
    with database() as db:
        return db.execute(
            f"""select {FIELDS} from analyses where owner_id=%s
                order by created_at desc,id limit %s offset %s""", (owner, limit, offset)
        ).fetchall()


def lookup(owner, identifier, *, include_image=False):
    columns = FIELDS + ", image" if include_image else FIELDS
    with database() as db:
        return db.execute(
            f"select {columns} from analyses where owner_id=%s and id=%s",
            (owner, identifier),
        ).fetchone()
