export type Rotta =
  | { pagina: "calendario" }
  | { pagina: "prenota"; data: string; turno: string }
  | { pagina: "link"; link: string }
  | { pagina: "personale" };

export function leggiRotta(hash: string): Rotta {
  const parti = hash.replace(/^#\/?/, "").split("/").map(decodeURIComponent);
  const [primo, secondo, terzo] = parti;
  if (primo === "prenota" && secondo && terzo) {
    return { pagina: "prenota", data: secondo, turno: terzo };
  }
  if (primo === "prenotazione" && secondo) return { pagina: "link", link: secondo };
  if (primo === "personale") return { pagina: "personale" };
  return { pagina: "calendario" };
}

export function hashDi(rotta: Rotta): string {
  switch (rotta.pagina) {
    case "calendario":
      return "#/";
    case "prenota":
      return `#/prenota/${rotta.data}/${encodeURIComponent(rotta.turno)}`;
    case "link":
      return `#/prenotazione/${encodeURIComponent(rotta.link)}`;
    case "personale":
      return "#/personale";
  }
}
