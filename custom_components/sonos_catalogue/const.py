"""Constantes de Sonos Catalogue."""

from datetime import timedelta
import logging

DOMAIN = "sonos_catalogue"
LOGGER = logging.getLogger(__package__)

STORAGE_KEY = f"{DOMAIN}.session"
STORAGE_VERSION = 1

# La session du site dure 10 jours : la consulter 4 fois par jour la prolonge.
UPDATE_INTERVAL = timedelta(hours=6)
# Jamais plus d'une connexion automatique par heure, pour ne pas bloquer le compte.
MIN_LOGIN_INTERVAL = timedelta(hours=1)

VERSION = "1.5.0"  # la meme que dans manifest.json
CONF_KEEP = "keep_password"
CONF_SERVICES = "services"
CONF_OFFERED = "offered"  # services proposes lors du dernier choix
CACHE_SIZE = 60  # pages du catalogue gardees en memoire
CARDS = ("sonos-catalogue-card.js", "sonos-catalogue-lecteur.js")
# Importe par les cartes elles-memes.
TEXTS = "sonos-catalogue-i18n.js"
