from src.config import Settings
from src.core.soap_client import GlobalSignSOAPClient
import os

def main():
    os.environ.pop('USERNAME', None)
    os.environ.pop('PASSWORD', None)
    os.environ.pop('BASE_URL', None)
    settings = Settings(_reload_from_env=True)
    wsdl = settings.BASE_URL + "ManagedSSLService?wsdl"
    client = GlobalSignSOAPClient(wsdl, settings)

    domain_id = "DSMS20003610626" 

    print(f"📤 Enviando solicitação para revogar o domínio {domain_id}...")

    resposta = client.revoke_domain(domain_id=domain_id)
    print("✅ Resposta da revogação:")
    print(resposta)

if __name__ == "__main__":
    main()
