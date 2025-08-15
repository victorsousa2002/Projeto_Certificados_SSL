from src.config import Settings
from src.core.soap_client import GlobalSignSOAPClient
import os

def listar_dominios():
    os.environ.pop('USERNAME', None)
    os.environ.pop('PASSWORD', None)
    os.environ.pop('BASE_URL', None)

    settings = Settings(_reload_from_env=True)
    wsdl = settings.BASE_URL + "ManagedSSLService?wsdl"
    client = GlobalSignSOAPClient(wsdl, settings)

    resposta = client.get_domains()

    print("📋 Lista de domínios encontrados:")
    try:
        detalhes = resposta.DomainDetails.DomainDetail
    except AttributeError:
        detalhes = []

    for d in detalhes:
        print(f"- {d.DomainName} | ID: {d.DomainID} | Status: {d.DomainStatus} | Code: {getattr(d, 'DomainValidationCode', 'N/A')}")

if __name__ == "__main__":
    listar_dominios()
