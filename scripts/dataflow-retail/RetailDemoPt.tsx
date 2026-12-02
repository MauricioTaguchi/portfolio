import { useEffect } from "react";
import type { DataRow } from "../data-utils";
import { BrazilRetailCase } from "./BrazilRetailCasePt";

interface Props {
  rows: DataRow[];
  columns: string[];
  onExport: () => void;
  notice: string;
}

export function RetailDemoPt({ rows, columns, onExport, notice }: Props) {
  useEffect(() => {
    document.documentElement.lang = "pt-BR";
    document.title = "Varejo brasileiro no DataFlow";
    const host = window.frameElement?.ownerDocument.documentElement;
    if (!host) return;
    const syncTheme = () => {
      if (host.dataset.theme) document.documentElement.dataset.theme = host.dataset.theme;
    };
    const initial = requestAnimationFrame(syncTheme);
    const observer = new MutationObserver(syncTheme);
    observer.observe(host, { attributes: true, attributeFilter: ["data-theme"] });
    return () => {
      cancelAnimationFrame(initial);
      observer.disconnect();
    };
  }, []);

  return <main className="retail-demo-pt" aria-labelledby="retail-case-title">
    <BrazilRetailCase rows={rows} columns={columns} />
    <button className="secondary" onClick={onExport}>Baixar CSV das oito atividades</button>
    <p role="status">{notice}</p>
  </main>;
}
