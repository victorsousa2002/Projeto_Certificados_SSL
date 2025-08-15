from src.config import Settings
from src.core.soap_client import GlobalSignSOAPClient
import os

def run():
    settings = Settings(_reload_from_env=True)
    wsdl = settings.BASE_URL + "ManagedSSLService?wsdl"
    client = GlobalSignSOAPClient(wsdl, settings)

    domain_id = "DSMS20003611944"

    resposta = client.verify_domain(domain_id)
    print("✅ Resposta:")
    print(resposta)

if __name__ == "__main__":
    run()
