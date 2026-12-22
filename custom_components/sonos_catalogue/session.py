"""Session web Sonos.

play.sonos.com utilise deux systemes documentes publiquement :
- NextAuth pour la session du site : https://next-auth.js.org/getting-started/rest-api
- Okta pour les identifiants : https://developer.okta.com/docs/guides/session-cookie/main/

Okta echange les identifiants contre un "sessionToken" a usage unique, que l'on
presente a l'adresse d'autorisation a la place de la page de connexion.
"""

from __future__ import annotations

from collections.abc import Callable
from typing import Any
from urllib.parse import urlencode

from aiohttp import ClientError, ClientResponse, ClientSession, ClientTimeout, CookieJar
from yarl import URL

SITE = URL("https://play.sonos.com")
IDENTITY = URL("https://login.sonos.com")
MAX_HOPS = 15


class SonosError(Exception):
    """Panne passagere ou reponse inattendue : on reessaiera."""


class SonosAuthError(SonosError):
    """Identifiants refuses, ou verification que l'on ne sait pas faire."""


class SonosSessionExpired(SonosError):
    """Session terminee : il faut se reconnecter."""


def new_cookie_jar() -> CookieJar:
    """Les valeurs doivent repartir exactement comme Sonos les a envoyees."""
    return CookieJar(quote_cookie=False)


def belongs_to_sonos(url: URL) -> bool:
    """Seules les adresses HTTPS de Sonos sont autorisees."""
    return url.scheme == "https" and f".{url.host}".endswith(".sonos.com")


class SonosSession:
    """Une session ouverte sur play.sonos.com."""

    def __init__(self, http: ClientSession, saved: dict[str, Any] | None = None) -> None:
        self._http = http
        self.ends_at: str | None = None
        if saved:
            self.ends_at = saved.get("fin")
            http.cookie_jar.update_cookies(saved.get("cookies") or {}, SITE)

    def export(self) -> dict[str, Any]:
        """De quoi reprendre la session apres un redemarrage."""
        cookies = self._http.cookie_jar.filter_cookies(SITE / "api/auth/session")
        return {
            "cookies": {name: morsel.value for name, morsel in cookies.items()},
            "fin": self.ends_at,
        }

    async def open(self, email: str, password: str) -> None:
        """Se connecter avec les identifiants Sonos."""
        csrf = (await self._json("GET", SITE / "api/auth/csrf")).get("csrfToken")
        begin = await self._json(
            "POST",
            SITE / "api/auth/signin/okta",
            data={"csrfToken": csrf or "", "callbackUrl": str(SITE), "json": "true"},
        )
        if not csrf or not begin.get("url"):
            raise SonosError("the Sonos site did not start the sign-in")

        proof = await self._prove_identity(email, password)
        await self._walk(URL(begin["url"], encoded=True), proof)
        if not await self.renew():
            raise SonosError("sign-in accepted, but no session was opened")

    async def renew(self) -> bool:
        """Prolonger la session. False si elle est terminee."""
        try:
            state = await self._json("GET", SITE / "api/auth/session")
        except SonosSessionExpired:
            return False
        if not state.get("user"):
            return False
        self.ends_at = state.get("expires")
        return True

    async def get(self, path: str) -> Any:
        """Lire une adresse du site (chemin deja encode)."""
        return await self._json("GET", URL(f"{SITE}".rstrip("/") + path, encoded=True))

    async def _prove_identity(self, email: str, password: str) -> str:
        """Authentification primaire Okta : renvoie le sessionToken."""
        # Adresse fixe : le mot de passe ne part jamais ailleurs.
        try:
            answer = await self._json(
                "POST",
                IDENTITY / "api/v1/authn",
                json={"username": email, "password": password},
            )
        except SonosSessionExpired:
            raise SonosAuthError("credentials refused") from None
        if answer.get("status") != "SUCCESS" or not answer.get("sessionToken"):
            raise SonosAuthError(f"unsupported verification: {answer.get('status')}")
        return answer["sessionToken"]

    async def _walk(self, url: URL, proof: str) -> None:
        """Suivre l'autorisation OAuth en presentant la preuve d'identite."""
        shown = False
        for _ in range(MAX_HOPS):
            if not shown and url.host == IDENTITY.host and url.path.endswith("/v1/authorize"):
                extra = urlencode({"sessionToken": proof, "prompt": "none"})
                url = URL(f"{url}{'&' if url.query_string else '?'}{extra}", encoded=True)
                shown = True

            async def read(response: ClientResponse) -> tuple[int, str | None]:
                return response.status, response.headers.get("Location")

            status, location = await self._send("GET", url, read)
            if not 300 <= status < 400 or not location:
                if status >= 400:
                    raise SonosError(f"authorization: HTTP {status}")
                if not shown:
                    raise SonosError("authorization address not found")
                return
            url = url.join(URL(location, encoded=True))
        raise SonosError("endless authorization")

    async def _json(self, method: str, url: URL, **body: Any) -> Any:
        async def read(response: ClientResponse) -> Any:
            if response.status in (401, 403) or 300 <= response.status < 400:
                raise SonosSessionExpired("access denied")
            if response.status >= 400:
                raise SonosError(f"{url.path.split('/')[2]}: HTTP {response.status}")
            try:
                return await response.json(content_type=None) or {}
            except ValueError:
                raise SonosError("unreadable answer") from None

        return await self._send(method, url, read, **body)

    async def _send(self, method: str, url: URL, read: Callable, **body: Any) -> Any:
        if not belongs_to_sonos(url):
            raise SonosError(f"address outside Sonos refused: {url.host}")
        try:
            async with self._http.request(
                method, url, allow_redirects=False, timeout=ClientTimeout(total=30), **body
            ) as response:
                return await read(response)
        except (ClientError, TimeoutError) as err:
            # Pas de detail : l'adresse peut contenir un jeton.
            raise SonosError(f"Sonos unreachable ({type(err).__name__})") from None
