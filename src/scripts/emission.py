import os
from pathlib import Path
from subprocess import run

def gerar_estrutura_diretorios(domains, settings):
    for domain in domains:
        domain_dir = Path("certificados") / domain
        domain_dir.mkdir(parents=True, exist_ok=True)

        key_path = domain_dir / f"{domain}.key"
        csr_path = domain_dir / f"{domain}.csr"

        cmd = [
            "openssl", "req", "-out", str(csr_path),
            "-new", "-newkey", "rsa:4096", "-nodes",
            "-keyout", str(key_path),
            "-subj", f"/C={settings.COUNTRY}/ST={settings.STATE}/L={settings.CITY}"
                     f"/O={settings.ORG_NAME}/OU={settings.ORG_UNIT}/CN={domain}"
        ]

        print(f"🔐 Gerando CSR para {domain}...")
        result = run(cmd, capture_output=True, text=True)
        if result.returncode == 0:
            print(f"✅ CSR e chave gerados com sucesso para {domain}")
        else:
            print(f"❌ Erro ao gerar CSR para {domain}:\n{result.stderr}")
