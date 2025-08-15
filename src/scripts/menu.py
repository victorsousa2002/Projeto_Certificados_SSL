import os
import sys
from pathlib import Path
import json

from src.scripts.emission import gerar_estrutura_diretorios
from src.scripts.decode_csr import decode_csr_from_path
from src.scripts.request_cert import solicitar_certificado

from src.config import Settings
settings = Settings(_reload_from_env=True)

LOG_DIR = Path("logs")
LOG_DIR.mkdir(exist_ok=True)


def salvar_decode_log(dominio: str, data: dict):
    log_path = Path("certificados") / dominio / "decode.json"
    with open(log_path, "w") as f:
        json.dump(data, f, indent=4)


def menu():
    while True:
        print("""
============================
 Emissão de Certificados MSSL 
============================
[1] Emissão de certificados (modo manual)
[2] Emissão de certificados em lote (via domains.txt)
[0] Sair
""")
        escolha = input("Escolha uma opção: ").strip()

        if escolha == "1":
            dominio = input("Digite o domínio (FQDN): ").strip()
            gerar_estrutura_diretorios([dominio], settings)
            csr_path = Path("certificados") / dominio / f"{dominio}.csr"
            resultado_decode = decode_csr_from_path(csr_path, settings)
            if resultado_decode:
                salvar_decode_log(dominio, resultado_decode)
                solicitar_certificado(csr_path, settings.DOMAIN_ID)  # Fixed: removed extra parenthesis
            else:
                print(f"❌ Falha no decode do CSR para {dominio}. Certificado não será solicitado.")

        elif escolha == "2":
            if not Path("domains.txt").exists():
                print("❌ Arquivo domains.txt não encontrado.")
                continue
            with open("domains.txt") as f:
                dominios = [linha.strip() for linha in f if linha.strip()]

            gerar_estrutura_diretorios(dominios, settings)
            total = len(dominios)
            sucesso = 0
            falhas = []

            for dominio in dominios:
                csr_path = Path("certificados") / dominio / f"{dominio}.csr"
                resultado_decode = decode_csr_from_path(csr_path, settings)  # Fixed: added settings parameter
                if resultado_decode:
                    salvar_decode_log(dominio, resultado_decode)
                    solicitar_certificado(csr_path, settings.DOMAIN_ID)  # Fixed: added domain_id parameter
                    sucesso += 1
                else:
                    falhas.append(dominio)
                    print(f"❌ Decode falhou para {dominio}. Certificado não será emitido.")

            print("""
📋 Resumo da Emissão em Lote:
-----------------------------
""")
            print(f"Domínios processados: {total}")
            print(f"Com sucesso: {sucesso}")
            print(f"Com falha no decode: {len(falhas)}")
            if falhas:
                print("Domínios com falha:")
                for f in falhas:
                    print(f"- {f}")

        elif escolha == "0":
            print("Saindo...")
            sys.exit(0)
        else:
            print("❌ Opção inválida. Tente novamente.")

if __name__ == "__main__":
    menu()
