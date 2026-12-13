import argparse
import csv
from statistics import mean

POLITICAS = ("bloqueio_fixo", "resposta_contextual")


def analisar(caminho):
    casos = {}
    with open(caminho, encoding="utf-8-sig", newline="") as arquivo:
        for linha in csv.DictReader(arquivo):
            caso, politica = linha["caso"], linha["politica"]
            tempos = tuple(int(linha[k]) for k in ("perda_s", "login_s", "retomada_s"))
            t0, t1, t2 = tempos
            if not 0 <= t0 <= t1 <= t2 or politica not in POLITICAS:
                raise ValueError(f"Linha inválida: {caso}, {politica}")
            if politica in casos.setdefault(caso, {}):
                raise ValueError(f"Linha duplicada: {caso}, {politica}")
            casos[caso][politica] = (t1 - t0, t2 - t1, t2 - t0)
    if not casos or any(set(par) != set(POLITICAS) for par in casos.values()):
        raise ValueError("São necessárias as duas políticas por caso.")
    return casos


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Análise offline de recuperação de supervisão")
    parser.add_argument("csv")
    args = parser.parse_args()
    casos = analisar(args.csv)
    print("Caso | Política | Login (s) | Após login (s) | Total (s)")
    for caso, par in sorted(casos.items()):
        for p in POLITICAS:
            login, atraso, total = par[p]
            print(f"{caso} | {p} | {login} | {atraso} | {total}")
    for p in POLITICAS:
        totais = [par[p][2] for par in casos.values()]
        print(f"{p}: média {mean(totais):.1f} s")
        for prazo in (30, 45, 60, 90):
            print(f"  Prazo {prazo} s: {sum(t > prazo for t in totais)}/{len(totais)} violações")
