from zeep import Client, Settings as ZeepSettings
from zeep.transports import Transport
from zeep.plugins import HistoryPlugin
from requests import Session
from src.config import Settings as AppSettings

class GlobalSignSOAPClient:
    def __init__(self, wsdl_path: str, app_settings: AppSettings):
        self.wsdl_url = wsdl_path
        self.settings = app_settings
        session = Session()
        
        # Add history plugin to track SOAP requests/responses
        self.history = HistoryPlugin()
        
        self.client = Client(
            wsdl=wsdl_path,
            transport=Transport(session=session),
            settings=ZeepSettings(strict=False),
            plugins=[self.history]  # Add the history plugin here
        )
        self.auth_token = {
            "UserName": app_settings.USERNAME,
            "Password": app_settings.PASSWORD
        }

    def get_mssl_profiles(self):
        return self.client.service.GetMSSLProfiles(
            Request={
                "QueryRequestHeader": {
                    "AuthToken": self.auth_token
                },
                "VettingLevel": self.settings.VETTING_LEVEL
            }
        )


    def get_domains(self, profile_id: str = None):
        request_data = {
            "QueryRequestHeader": {
                "AuthToken": self.auth_token
            }
        }

        if profile_id:
            request_data["ProfileID"] = profile_id

        # VettingLevel OV será padrão se definido no .env
        if self.settings.VETTING_LEVEL:
            request_data["VettingLevel"] = self.settings.VETTING_LEVEL

        return self.client.service.GetDomains(Request=request_data)
        

    def add_domain_to_profile(
        self,
        profile_id: str,
        domain_name: str,
        vetting_type: str = "DNS"
    ):
        ContactInfoType = self.client.get_type("ns0:ContactInfo")
    
        contact_info = ContactInfoType(
            FirstName=self.settings.CONTACT_FIRST_NAME,
            LastName=self.settings.CONTACT_LAST_NAME,
            Phone=self.settings.CONTACT_PHONE,
            Email=self.settings.CONTACT_EMAIL
        )
    
        # Criação do dicionário diretamente para o conteúdo de Request
        request_payload = {
            "OrderRequestHeader": {
                "AuthToken": self.auth_token
            },
            "MSSLProfileID": profile_id,
            "DomainName": domain_name,
            "VettingLevel": self.settings.VETTING_LEVEL,
            "VettingType": vetting_type.upper(),
            "ContactInfo": contact_info
        }
    
        print("📤 Enviando AddDomainToProfile:")
        print(request_payload)
    
        # Passa diretamente como keyword argument
        return self.client.service.AddDomainToProfile(Request=request_payload)

    
    def revoke_domain(self, domain_id: str):
        request_data = {
            "Request": {
                "OrderRequestHeader": {
                    "AuthToken": self.auth_token
                },
                "MSSLDomainID": domain_id,
                "ModifyDomainOperation": "delete"
            }
        }
    
        print("📤 Enviando ModifyMSSLDomain para revogar:")
        print(request_data)
    
        return self.client.service.ModifyMSSLDomain(**request_data)


    def verify_domain(self, domain_id: str):
        vetting_type = "DNS"
        request_data = {
            "Request": {
                "OrderRequestHeader": {
                    "AuthToken": self.auth_token
                },
                "DomainID": domain_id,
                "TagLocation": "ufba.br",
                "VettingType": vetting_type
            }
        }

        print(f"📤 Verificando domínio {domain_id} com método {vetting_type}...")
        return self.client.service.VerifyMsslDomain(**request_data)
    

    def decode_csr(self, csr_string: str):
        request_data = {
            "Request": {
                "AuthToken": self.auth_token,
                "CSR": csr_string
            }
        }
    
        return self.client.service.DecodeCSR(**request_data)