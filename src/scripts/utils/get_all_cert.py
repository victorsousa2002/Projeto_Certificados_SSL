import requests
from lxml import etree
from src.config import Settings


def listar_pedidos_modificados(from_date: str, to_date: str):
    settings = Settings(_reload_from_env=True)

    soap_request = f"""<?xml version="1.0" encoding="UTF-8"?>
<soapenv:Envelope xmlns:soapenv="http://schemas.xmlsoap.org/soap/envelope/" 
    xmlns:v1="https://system.globalsign.com/kb/ws/v1/">
  <soapenv:Header/>
  <soapenv:Body>
    <v1:GetModifiedOrders>
      <Request>
        <QueryRequestHeader>
          <AuthToken>
            <UserName>{settings.USERNAME}</UserName>
            <Password>{settings.PASSWORD}</Password>
          </AuthToken>
        </QueryRequestHeader>
        <FromDate>{from_date}</FromDate>
        <ToDate>{to_date}</ToDate>
      </Request>
    </v1:GetModifiedOrders>
  </soapenv:Body>
</soapenv:Envelope>"""

    headers = {"Content-Type": "text/xml; charset=utf-8"}
    print("🔍 Consultando pedidos modificados...")
    print("\n🧾 SOAP Request enviado:")
    print(soap_request)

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

    # Encontra o nó <OrderDetails> dentro da resposta
    order_details_node = tree.find(
        './/ns2:GetModifiedOrdersResponse/Response/OrderDetails',
        namespaces=ns
    )
    if order_details_node is None:
        print("\n⚠️ Nenhum detalhe de pedidos encontrado na resposta.")
        return None

    orders = []
    # Itera por cada <OrderDetail> (sem namespace nos filhos)
    for od in order_details_node.findall('OrderDetail'):
        info = od.find('OrderInfo')
        if info is None:
            continue

        order_data = {
            'OrderID':       info.findtext('OrderId'),
            'CommonName':    info.findtext('DomainName'),
            'OrderStatus':   info.findtext('OrderStatus'),
            'OrderDate':     info.findtext('OrderDate'),
            'ProductCode':   info.findtext('ProductCode'),
            'BaseOption':    info.findtext('BaseOption'),
            'Price':         info.findtext('Price'),
            'Currency':      info.findtext('Currency'),
        }
        orders.append(order_data)

    if not orders:
        print("⚠️ Nenhum certificado encontrado no período informado.")
    else:
        print(f"\n✅ {len(orders)} certificados encontrados:")
        for o in orders:
            print(f" - OrderID: {o['OrderID']}, CN: {o['CommonName']}, "
                  f"Status: {o['OrderStatus']}, Data: {o['OrderDate']}")

    return orders


# 🔥 Teste:
if __name__ == "__main__":
    from_date = "2025-06-12T00:00:00.000-03:00"
    to_date   = "2025-06-14T23:59:59.000-03:00"
    listar_pedidos_modificados(from_date, to_date)
