"""Logos des services de musique.

Sonos publie la liste des logos de ses partenaires a une adresse ouverte, celle
que lisent ses propres applis. Les images restent chez Sonos : ce sont des
marques deposees, et elles y sont toujours a jour.
"""

from __future__ import annotations

import re

from aiohttp import ClientError, ClientSession, ClientTimeout

LOGOS = "https://service-catalog.ws.sonos.com/mslogo"
IMAGE = re.compile(
    r'placement="square:large"[^>]*>\s*'
    r"(https://integration-image-assets\.ws\.sonos\.com/([\w.-]+)/[\w.%/~-]+)\s*<"
)


async def fetch_logos(http: ClientSession) -> dict[str, str]:
    """Adresse du logo de chaque service. Vide si Sonos ne repond pas : ce n'est que du decor."""
    try:
        async with http.get(LOGOS, timeout=ClientTimeout(total=10)) as response:
            if response.status != 200:
                return {}
            page = await response.text()
    except ClientError, TimeoutError, UnicodeDecodeError:
        return {}
    return {service: address for address, service in IMAGE.findall(page)}
