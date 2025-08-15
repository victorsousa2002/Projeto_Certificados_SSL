from src.config import Settings
from src.core.soap_client import GlobalSignSOAPClient
import os

# Remove env vars do cache do pydantic
os.environ.pop('USERNAME', None)
os.environ.pop('PASSWORD', None)
os.environ.pop('BASE_URL', None)

settings = Settings(_reload_from_env=True)
wsdl = settings.BASE_URL + "ManagedSSLService?wsdl"
client = GlobalSignSOAPClient(wsdl, settings)

resposta = client.get_mssl_profiles()

try:
    perfis = resposta.SearchMSSLProfileDetails.SearchMsslProfileDetail
except AttributeError:
    perfis = []

print("📋 Perfis MSSL encontrados:")
if not perfis:
    print("❌ Nenhum perfil encontrado.")
else:
    for p in perfis:
        print(f"- ID: {p.MSSLProfileId} | Vetting: {p.VettingLevel} | Status: {p.MSSLPlofileStatus}")
