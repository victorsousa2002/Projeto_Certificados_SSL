import requests
from lxml import etree
from src.config import Settings


def consultar_por_order_id(order_id: str):
    settings = Settings(_reload_from_env=True)

    soap_request = f"""<?xml version="1.0" encoding="UTF-8"?>
<soapenv:Envelope xmlns:soapenv="http://schemas.xmlsoap.org/soap/envelope/"
    xmlns:v1="https://system.globalsign.com/kb/ws/v1/">
   <soapenv:Header/>
   <soapenv:Body>
      <v1:GetOrderByOrderID>
         <Request>
            <QueryRequestHeader>
               <AuthToken>
                  <UserName>{settings.USERNAME}</UserName>
                  <Password>{settings.PASSWORD}</Password>
               </AuthToken>
            </QueryRequestHeader>
            <OrderID>{order_id}</OrderID>
         </Request>
      </v1:GetOrderByOrderID>
   </soapenv:Body>
</soapenv:Envelope>"""

    headers = {"Content-Type": "text/xml; charset=utf-8"}

    print(f"\n📤 Enviando requisição para consultar OrderID: {order_id}")

    try:
        response = requests.post(
            url=settings.QUERY_URL,
            data=soap_request.encode('utf-8'),
            headers=headers,
            timeout=60
        )
    except requests.RequestException as e:
        print(f"❌ Erro na requisição HTTP: {e}")
        return None

    print(f"\n📨 HTTP Status: {response.status_code}")
    print("\n🧾 XML da resposta:")
    print(response.text)

    if response.status_code != 200:
        print(f"❌ Erro HTTP {response.status_code}")
        return None

    tree = etree.fromstring(response.content)
    ns = {'ns2': 'https://system.globalsign.com/kb/ws/v1/'}

    # Corrigido: Adicionado caminho mais específico para OrderDetail
    order_detail = tree.find('.//ns2:GetOrderByOrderIDResponse/Response/OrderDetail', namespaces=ns)

    if order_detail is None:
        print("\n⚠️ Nenhum detalhe de pedido encontrado na resposta.")
        return None

    order_info = order_detail.find('OrderInfo')

    if order_info is None:
        print("\n⚠️ Nenhuma informação do pedido encontrada.")
        return None

    order_data = {
        'OrderID': order_info.findtext('OrderId'),
        'CommonName': order_info.findtext('DomainName'),
        'OrderStatus': order_info.findtext('OrderStatus'),
        'OrderDate': order_info.findtext('OrderDate'),
        'ProductCode': order_info.findtext('ProductCode'),
        'BaseOption': order_info.findtext('BaseOption'),
        'Price': order_info.findtext('Price'),
        'Currency': order_info.findtext('Currency')
    }

    print(f"\n✅ Resultado para OrderID {order_id}:")
    for k, v in order_data.items():
        print(f"   {k}: {v}")

    return order_data


# 🔥 Exemplo de uso:
if __name__ == "__main__":
    consultar_por_order_id("CEPO250614358815")
