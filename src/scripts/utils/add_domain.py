from src.config import Settings
from src.core.soap_client import GlobalSignSOAPClient
import os

def run():
    # Força recarregamento limpo do .env
    os.environ.pop("USERNAME", None)
    os.environ.pop("PASSWORD", None)
    os.environ.pop("BASE_URL", None)

    settings = Settings(_reload_from_env=True)
    wsdl = settings.BASE_URL + "ManagedSSLService?wsdl"
    client = GlobalSignSOAPClient(wsdl, settings)

    # Verificação das variáveis obrigatórias
    required = [
        settings.CONTACT_FIRST_NAME,
        settings.CONTACT_LAST_NAME,
        settings.CONTACT_PHONE,
        settings.CONTACT_EMAIL,
        settings.MSSLPROFILEID,
        settings.VETTING_LEVEL,
        settings.VETTING_TYPE,
    ]
    if not all(required):
        print("❌ ERRO: Campos obrigatórios ausentes no .env")
        return

    # Domínio a ser adicionado (altere aqui conforme necessário)
    domain_name = "ufba.br"
    profile_id = settings.MSSLPROFILEID
    vetting_type = settings.VETTING_TYPE.upper()

    print(f"📤 Adicionando domínio {domain_name} ao perfil {profile_id}...")

    try:
        resposta = client.add_domain_to_profile(
            profile_id=profile_id,
            domain_name=domain_name,
            vetting_type=vetting_type
        )
        print("✅ Resposta:")
        print(resposta)
    except Exception as e:
        print("❌ Erro ao adicionar domínio:")
        print(e)

if __name__ == "__main__":
    run()
