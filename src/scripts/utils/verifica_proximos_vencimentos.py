# scripts/verifica_proximos_vencimentos.py
import requests
import xml.etree.ElementTree as ET
import re
from typing import Optional

class VerificaVencimentosService:
    def __init__(self, base_url: str, username: str, password: str):
        self.base_url = base_url + "/GASService"
        self.username = username
        self.password = password

    def validar_data(self, data: str) -> bool:
        padrao = r"^\d{4}-\d{2}-\d{2}$"
        return re.match(padrao, data) is not None

    def obter_dados(self, expiration_from_date: str, expiration_to_date: str) -> str:
        print(self.username)  
        SOAPEnvelope = f"""
        <soapenv:Envelope xmlns:soapenv="http://schemas.xmlsoap.org/soap/envelope/" xmlns:v1="https://system.globalsign.com/kb/ws/v1/">
           <soapenv:Header/>
           <soapenv:Body>
              <v1:GetOrderByExpirationDate>
                 <Request>
                    <QueryRequestHeader>
                       <AuthToken>
                          <UserName>{self.username}</UserName>
                          <Password>{self.password}</Password>
                       </AuthToken>
                    </QueryRequestHeader>
                    <ExpirationFromDate>{expiration_from_date}</ExpirationFromDate>
                    <ExpirationToDate>{expiration_to_date}</ExpirationToDate>
                    <FQDN>ufba.br</FQDN>
                    <OrderKind></OrderKind>
                    <OrderStatus></OrderStatus>
                    <SubID></SubID>
                 </Request>
              </v1:GetOrderByExpirationDate>
           </soapenv:Body>
        </soapenv:Envelope>
        """
        options = {
            "content-type": "text/xml;charset=UTF-8"
        }

        try:
            response = requests.post(self.base_url, data=SOAPEnvelope, headers=options)
            response.raise_for_status()
            return response.text
        except requests.exceptions.RequestException as e:
            raise Exception(f"Erro na requisição: {e}")
    
    def processar_resposta(self, xml: str) -> None:
        print(xml)
        try:
            root = ET.fromstring(xml)
            with open("proximos_vencimentos", "w") as file:
                for order in root.findall(".//SearchOrderDetail"):
                    fqdn = order.find("FQDN").text if order.find("FQDN") is not None else "N/A"
                    organization_name = order.find("OrganizationName").text if order.find("OrganizationName") is not None else "N/A"
                    order_request_date = order.find("OrderRequestDate").text if order.find("OrderRequestDate") is not None else "N/A"
                    order_issue_date = order.find("OrderIssueDate").text if order.find("OrderIssueDate") is not None else "N/A"
                    
                    print(f"FQDN: {fqdn}\n")
                    print(f"Organization Name: {organization_name}\n")
                    print(f"Order Request Date: {order_request_date}\n")
                    print(f"Order Issue Date: {order_issue_date}\n")
                    print("-" * 40 + "\n")

                    file.write(f"FQDN: {fqdn}\n")
                    file.write(f"Organization Name: {organization_name}\n")
                    file.write(f"Order Request Date: {order_request_date}\n")
                    file.write(f"Order Issue Date: {order_issue_date}\n")
                    file.write("-" * 40 + "\n")
        except ET.ParseError as e:
            raise Exception(f"Erro ao parsear XML: {e}")

    def executar(self) -> None:
        while True:
            expiration_from_date = input("Digite a data inicial (AAAA-MM-DD): ").strip()
            if self.validar_data(expiration_from_date):
                break
            print("Formato inválido! Use AAAA-MM-DD.")
        
        while True:
            expiration_to_date = input("Digite a data final (AAAA-MM-DD): ").strip()
            if self.validar_data(expiration_to_date):
                break
            print("Formato inválido! Use AAAA-MM-DD.")

        try:
            xml = self.obter_dados(expiration_from_date, expiration_to_date)
            self.processar_resposta(xml)
            print("Dados gravados no arquivo 'proximos_vencimentos'.")
        except Exception as e:
            print(f"Erro: {e}")
