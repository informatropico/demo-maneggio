"""Hash delle password con scrypt (libreria standard)."""

import hashlib
import hmac
import secrets

_N, _R, _P = 2**14, 8, 1


class ScryptHashPassword:
    def calcola(self, password: str) -> str:
        sale = secrets.token_bytes(16)
        chiave = hashlib.scrypt(password.encode(), salt=sale, n=_N, r=_R, p=_P)
        return f"scrypt${_N}${_R}${_P}${sale.hex()}${chiave.hex()}"

    def verifica(self, password: str, hash_password: str) -> bool:
        try:
            schema, n, r, p, sale, chiave = hash_password.split("$")
        except ValueError:
            return False
        if schema != "scrypt":
            return False
        calcolata = hashlib.scrypt(
            password.encode(), salt=bytes.fromhex(sale), n=int(n), r=int(r), p=int(p)
        )
        return hmac.compare_digest(calcolata.hex(), chiave)
