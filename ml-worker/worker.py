import asyncio
import logging
import os

import psycopg
from arq import cron
from arq.connections import RedisSettings

from inference import classify

log = logging.getLogger(__name__)


def process_one(identifier=None):
    # O bloqueio e o resultado pertencem à mesma transação. Uma queda libera a tarefa.
    with psycopg.connect(os.environ["DATABASE_URL"], options=os.getenv("CAFE_PG_OPTIONS", "-c search_path=cafevisao")) as db:
        row = db.execute("""select id, image, species from analyses
                            where status='pending' and (%s::uuid is null or id=%s)
                            order by created_at limit 1 for update skip locked""",
                         (identifier, identifier)).fetchone()
        if row is None:
            return False
        identifier, image, species = row
        try:
            result = classify(image, species)
        except FileNotFoundError:
            result = ("failed", None, None, "Modelo indisponível para esta espécie.")
        except Exception:
            log.exception("Falha na inferência %s", identifier)
            result = ("failed", None, None, "Falha na inferência. Verifique o modelo e a imagem.")
        db.execute("""update analyses set status=%s, diagnosis=%s, confidence=%s,
                      recommendation=%s where id=%s""", (*result, identifier))
        return True


async def analyze_leaf(ctx):
    for _ in range(10):
        if not await asyncio.to_thread(process_one):
            break


class WorkerSettings:
    functions = [analyze_leaf]
    cron_jobs = [cron(analyze_leaf, second=set(range(0, 60, 3)), run_at_startup=True)]
    redis_settings = RedisSettings.from_dsn(os.getenv("REDIS_URL", "redis://redis:6379"))
