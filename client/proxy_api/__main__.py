"""``python -m client.proxy_api`` — run the proxy with uvicorn.

Console-script equivalent: ``sentinia-proxy`` (see pyproject ``[project.scripts]``).
"""

from __future__ import annotations

import uvicorn

from engine.config.settings import get_settings


def main() -> None:
    settings = get_settings()
    uvicorn.run(
        "client.proxy_api.app:create_app",
        factory=True,
        host=settings.host,
        port=settings.port,
        log_level=settings.log_level.lower(),
    )


if __name__ == "__main__":
    main()
