"""Legacy ARQ entry point. The portfolio application runs in docs/index.html."""
from arq.connections import RedisSettings


async def analyze_leaf(ctx, image_path: str, species: str = "arabica"):
    """Fail explicitly when invoked without a validated inference model."""
    raise RuntimeError(
        "No trained diagnostic model is installed. "
        "Use the browser application for descriptive color analysis."
    )


class WorkerSettings:
    functions = [analyze_leaf]
    redis_settings = RedisSettings(host="redis", port=6379)
