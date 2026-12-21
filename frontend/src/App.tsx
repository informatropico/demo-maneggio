import { useEffect, useState } from "react";
import { leggiRotta, type Rotta } from "./logic/navigazione.ts";
import { Calendario } from "./pages/Calendario.tsx";
import { LinkPersonale } from "./pages/LinkPersonale.tsx";
import { Prenota } from "./pages/Prenota.tsx";

function useRotta(): Rotta {
  const [rotta, setRotta] = useState(() => leggiRotta(window.location.hash));
  useEffect(() => {
    const aggiorna = () => {
      setRotta(leggiRotta(window.location.hash));
      window.scrollTo(0, 0);
    };
    window.addEventListener("hashchange", aggiorna);
    return () => window.removeEventListener("hashchange", aggiorna);
  }, []);
  return rotta;
}

export function App() {
  const rotta = useRotta();
  return (
    <>
      <header className="barra">
        <a href="#/">Passeggiate a cavallo</a>
      </header>
      <main>
        {rotta.pagina === "calendario" && <Calendario />}
        {rotta.pagina === "prenota" && (
          <Prenota key={`${rotta.data}-${rotta.turno}`} data={rotta.data} turno={rotta.turno} />
        )}
        {rotta.pagina === "link" && <LinkPersonale key={rotta.link} link={rotta.link} />}
      </main>
    </>
  );
}
