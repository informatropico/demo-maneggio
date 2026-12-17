import { useEffect, useState } from "react";
import { fetchHealth, type HealthResponse } from "./api/health.ts";

type State =
  | { kind: "loading" }
  | { kind: "loaded"; health: HealthResponse }
  | { kind: "unreachable"; error: string };

export function App() {
  const [state, setState] = useState<State>({ kind: "loading" });

  useEffect(() => {
    const controller = new AbortController();
    fetchHealth(controller.signal)
      .then((health) => setState({ kind: "loaded", health }))
      .catch((error: unknown) => {
        if (controller.signal.aborted) return;
        setState({ kind: "unreachable", error: String(error) });
      });
    return () => controller.abort();
  }, []);

  return (
    <main>
      <h1>Maneggio</h1>
      <p>Stato del sistema</p>
      <StatusLine label="API" ok={state.kind === "loaded"} pending={state.kind === "loading"} />
      <StatusLine
        label="Database"
        ok={state.kind === "loaded" && state.health.database === "ok"}
        pending={state.kind === "loading"}
      />
      {state.kind === "unreachable" && (
        <p className="error">Backend non raggiungibile: {state.error}</p>
      )}
    </main>
  );
}

function StatusLine({ label, ok, pending }: { label: string; ok: boolean; pending: boolean }) {
  const text = pending ? "verifica…" : ok ? "connesso" : "non connesso";
  const tone = pending ? "pending" : ok ? "ok" : "ko";
  return (
    <p className="status">
      <span className={`dot ${tone}`} aria-hidden="true" />
      {label}: <strong>{text}</strong>
    </p>
  );
}
