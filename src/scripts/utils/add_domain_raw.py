import os
import requests
from xml.dom.minidom import parseString

# Carrega do ambiente
USERNAME = os.getenv("USERNAME")
PASSWORD = os.getenv("PASSWORD")
MSSL_PROFILE_ID = os.getenv("MSSLPROFILEID")
VETTING_LEVEL = os.getenv("VETTING_LEVEL", "OV")
VETTING_TYPE = os.getenv("VETTING_TYPE", "DNS")
CONTACT_FIRST_NAME = os.getenv("CONTACT_FIRST_NAME")
CONTACT_LAST_NAME = os.getenv("CONTACT_LAST_NAME")
CONTACT_PHONE = os.getenv("CONTACT_PHONE")
CONTACT_EMAIL = os.getenv("CONTACT_EMAIL")

domain = "ufba.br"
url = "https://system.globalsign.com/kb/ws/v1/ManagedSSLService"

xml = f"""<?xml version="1.0" encoding="utf-8"?>
<soapenv:Envelope xmlns:soapenv="http://schemas.xmlsoap.org/soap/envelope/" xmlns:v1="https://system.globalsign.com/kb/ws/v1/">
   <soapenv:Header/>
   <soapenv:Body>
      <v1:AddDomainToProfile>
         <v1:Request>
            <v1:OrderRequestHeader>
               <v1:AuthToken>
                  <v1:UserName>{USERNAME}</v1:UserName>
                  <v1:Password>{PASSWORD}</v1:Password>
               </v1:AuthToken>
            </v1:OrderRequestHeader>
            <v1:MSSLProfileID>{MSSL_PROFILE_ID}</v1:MSSLProfileID>
            <v1:DomainName>{domain}</v1:DomainName>
            <v1:VettingLevel>{VETTING_LEVEL}</v1:VettingLevel>
            <v1:VettingType>{VETTING_TYPE}</v1:VettingType>
            <v1:ContactInfo>
               <v1:FirstName>{CONTACT_FIRST_NAME}</v1:FirstName>
               <v1:LastName>{CONTACT_LAST_NAME}</v1:LastName>
               <v1:Phone>{CONTACT_PHONE}</v1:Phone>
               <v1:Email>{CONTACT_EMAIL}</v1:Email>
            </v1:ContactInfo>
         </v1:Request>
      </v1:AddDomainToProfile>
   </soapenv:Body>
</soapenv:Envelope>
"""

headers = {
    "Content-Type": "text/xml; charset=utf-8",
    "SOAPAction": "AddDomainToProfile"
}

print(f"\n📤 Enviando requisição para adicionar domínio: {domain}\n")
print("📦 XML enviado:\n" + "-" * 60)
print(xml)
print("-" * 60)

try:
    response = requests.post(url, data=xml.encode("utf-8"), headers=headers)
except requests.exceptions.RequestException as e:
    print(f"❌ Erro de rede: {e}")
    exit()

print(f"\n📥 Código HTTP: {response.status_code}")
print("📑 Headers da resposta:")
for k, v in response.headers.items():
    print(f"  {k}: {v}")

print("\n📄 Corpo da resposta:")

try:
    dom = parseString(response.text)
    print(dom.toprettyxml(indent="  "))
except Exception:
    print(response.text)
