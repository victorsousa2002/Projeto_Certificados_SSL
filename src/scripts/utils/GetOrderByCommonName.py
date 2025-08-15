import requests
from lxml import etree
from src.config import Settings


def consultar_por_common_name(common_name: str):
    settings = Settings(_reload_from_env=True)

    soap_request = f"""<?xml version="1.0" encoding="UTF-8"?>
<soapenv:Envelope xmlns:soapenv="http://schemas.xmlsoap.org/soap/envelope/" xmlns:v1="https://system.globalsign.com/kb/ws/v1/">
   <soapenv:Header/>
   <soapenv:Body>
      <v1:GetOrderByCommonName>
         <Request>
            <QueryRequestHeader>
               <AuthToken>
                  <UserName>{settings.USERNAME}</UserName>
                  <Password>{settings.PASSWORD}</Password>
               </AuthToken>
            </QueryRequestHeader>
            <CommonName>{common_name}</CommonName>
         </Request>
      </v1:GetOrderByCommonName>
   </soapenv:Body>
</soapenv:Envelope>"""

    print(f"🔍 Buscando certificado pelo Common Name: {common_name}")
    headers = {"Content-Type": "text/xml; charset=utf-8"}

    try:
        response = requests.post(
            url=settings.QUERY_URL,
            data=soap_request.encode('utf-8'),
            headers=headers,
            timeout=30
        )
    except requests.RequestException as e:
        print(f"❌ Erro na requisição: {e}")
        return None

    if response.status_code != 200:
        print(f"❌ Erro HTTP {response.status_code}")
        print(response.text)
        return None

    tree = etree.fromstring(response.content)
    ns = {'ns2': 'https://system.globalsign.com/kb/ws/v1/'}

    # Verificar erros
    success_code = tree.findtext('.//ns2:SuccessCode', namespaces=ns)
    if success_code == "-1":
        error_message = tree.findtext('.//ns2:ErrorMessage', namespaces=ns)
        print(f"❌ Erro na API: {error_message}")
        return None

    order_id = tree.findtext('.//ns2:OrderID', namespaces=ns)
    dvc = tree.findtext('.//ns2:DVC', namespaces=ns)  # Domain Validation Code, se vier

    if order_id:
        print(f"✅ OrderID encontrado: {order_id}")
        return {'OrderID': order_id, 'DVC': dvc}
    else:
        print("⚠️ Nenhum OrderID encontrado para esse Common Name.")
        return None


# 🔥 Exemplo de uso:
if __name__ == "__main__":
    consultar_por_common_name("teste002.ufba.br")
