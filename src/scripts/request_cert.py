import os
import json
from src.config import Settings
from src.core.soap_client import GlobalSignSOAPClient
from pathlib import Path
from typing import Optional, Dict, Any


def solicitar_certificado(csr_path: Path, domain_id: str) -> Optional[Dict[str, Any]]:
    """
    Solicita um certificado SSL e salva os arquivos resultantes na pasta do domínio.
    
    Args:
        csr_path: Caminho para o arquivo CSR
        domain_id: ID do domínio no GlobalSign
        
    Returns:
        Dicionário com informações do certificado ou None em caso de erro
    """
    settings = Settings(_reload_from_env=True)
    wsdl = f"{settings.BASE_URL.rstrip('/')}/ManagedSSLService?wsdl"
    client = GlobalSignSOAPClient(wsdl, settings)

    if not csr_path.exists():
        print(f"❌ CSR não encontrado: {csr_path}")
        return None

    with csr_path.open("r") as f:
        csr = f.read()

    profile_id = settings.MSSLPROFILEID
    base_option = settings.BASE_OPTION  # Get from settings instead of hardcoding

    # Check if the domain is appropriate for the base_option
    domain_name = csr_path.stem
    if base_option == "Wildcard" and not domain_name.startswith("*"):
        print(f"⚠️ Aviso: Usando BaseOption=Wildcard para um domínio que não é wildcard: {domain_name}")
        print("   Isso pode causar um erro na API. Verifique o valor de BASE_OPTION no .env")

    contact_info = {
        "FirstName": settings.CONTACT_FIRST_NAME,
        "LastName": settings.CONTACT_LAST_NAME,
        "Phone": settings.CONTACT_PHONE,
        "Email": settings.CONTACT_EMAIL
    }

    request_data = {
        "Request": {
            "OrderRequestHeader": {
                "AuthToken": client.auth_token
            },
            "OrderRequestParameter": {
                "ProductCode": "PV_SHA2",
                "BaseOption": base_option,  # Use from settings
                "OrderKind": "new",
                "Licenses": 1,
                "CSR": csr,
                "ValidityPeriod": {
                    "Months": 12
                },
                "Options": {
                    "Option": [
                        {
                            "OptionName": "SAN",
                            "OptionValue": "false"
                        }
                    ]
                }
            },
            "MSSLProfileID": profile_id,
            "MSSLDomainID": domain_id,
            "ContactInfo": contact_info,
            "Extensions": {
                "Extension": []
            }
        }
    }

    print(f"📤 Solicitando certificado para {domain_name}...")
    print(f"   Usando BaseOption: {base_option} (definido no .env)")
    
    try:
        resposta = client.client.service.PVOrder(**request_data)
        # 🔍 DEBUG: Exibir resposta bruta da API
        try:
            from zeep import helpers
    
            # Serialize the response object to a dictionary
            resposta_dict = helpers.serialize_object(resposta)
            print("\n📜 DEBUG: Resposta bruta da API serializada:")
            print(json.dumps(resposta_dict, indent=4))
    
            # Try to access history if available
            if hasattr(client, 'history') and client.history.last_received:
                from lxml import etree
                xml_response = client.history.last_received["envelope"]
                xml_str = etree.tostring(xml_response, pretty_print=True).decode()
                print("\n🧾 DEBUG: XML bruto da resposta:")
                print(xml_str)
            else:
                print("\n⚠️ Histórico SOAP não disponível (client.history não encontrado)")

        except Exception as e:
            print(f"⚠️ DEBUG: Não foi possível gerar debug da resposta. Erro: {e}")

        
        
        # Check for errors in the response
        if hasattr(resposta, 'OrderResponseHeader') and hasattr(resposta.OrderResponseHeader, 'SuccessCode'):
            if resposta.OrderResponseHeader.SuccessCode != 0:
                print("❌ Erro na solicitação do certificado:")
                if hasattr(resposta.OrderResponseHeader, 'Errors'):
                    for error in resposta.OrderResponseHeader.Errors.Error:
                        print(f"   Código: {error.ErrorCode}")
                        print(f"   Campo: {error.ErrorField}")
                        print(f"   Mensagem: {error.ErrorMessage}")
                        
                # Provide guidance on how to fix the error
                if 'CommonName,BaseOption' in str(resposta):
                    print("\n💡 Sugestão: Verifique se o valor de BASE_OPTION no .env está correto:")
                    print("   - Para domínios normais (exemplo.com), use BASE_OPTION=Standard")
                    print("   - Para domínios wildcard (*.exemplo.com), use BASE_OPTION=Wildcard")
                
                return None
        
        # Se chegou aqui, o certificado foi emitido com sucesso
        print("✅ Certificado emitido com sucesso!")
        
        # Diretório onde os arquivos serão salvos
        domain_dir = csr_path.parent
        
        # Informações sobre os arquivos salvos
        saved_files = {}
        
        # Salvar informações do certificado em JSON
        cert_info = {}
        if hasattr(resposta, 'OrderID'):
            cert_info['OrderID'] = resposta.OrderID
        
        if hasattr(resposta, 'PVOrderDetail') and hasattr(resposta.PVOrderDetail, 'CertificateInfo'):
            cert_info.update({
                'CommonName': resposta.PVOrderDetail.CertificateInfo.CommonName,
                'SerialNumber': resposta.PVOrderDetail.CertificateInfo.SerialNumber,
                'StartDate': str(resposta.PVOrderDetail.CertificateInfo.StartDate),
                'EndDate': str(resposta.PVOrderDetail.CertificateInfo.EndDate),
                'SubjectName': resposta.PVOrderDetail.CertificateInfo.SubjectName
            })
        
        # Salvar o JSON com informações do certificado
        cert_info_path = domain_dir / "certificate_info.json"
        with open(cert_info_path, 'w') as f:
            json.dump(cert_info, f, indent=4)
        saved_files['info'] = str(cert_info_path)
        
        # Salvar o certificado do servidor
        if (hasattr(resposta, 'PVOrderDetail') and 
            hasattr(resposta.PVOrderDetail, 'Fulfillment') and 
            hasattr(resposta.PVOrderDetail.Fulfillment, 'ServerCertificate')):
            
            # Certificado X509
            x509_path = domain_dir / f"{domain_name}.crt"
            with open(x509_path, 'w') as f:
                f.write(resposta.PVOrderDetail.Fulfillment.ServerCertificate.X509Cert)
            saved_files['certificate'] = str(x509_path)
            
            # Certificado PKCS7
            pkcs7_path = domain_dir / f"{domain_name}.p7b"
            with open(pkcs7_path, 'w') as f:
                f.write(resposta.PVOrderDetail.Fulfillment.ServerCertificate.PKCS7Cert)
            saved_files['pkcs7'] = str(pkcs7_path)
        
        # Salvar os certificados CA
        if (hasattr(resposta, 'PVOrderDetail') and 
            hasattr(resposta.PVOrderDetail, 'Fulfillment') and 
            hasattr(resposta.PVOrderDetail.Fulfillment, 'CACertificates')):
            
            # Bundle de CAs
            ca_bundle_path = domain_dir / f"{domain_name}.ca-bundle"
            with open(ca_bundle_path, 'w') as f:
                for ca_cert in resposta.PVOrderDetail.Fulfillment.CACertificates.CACertificate:
                    f.write(ca_cert.CACert)
                    f.write("\n")
            saved_files['ca_bundle'] = str(ca_bundle_path)
            
            # Certificados CA individuais
            for ca_cert in resposta.PVOrderDetail.Fulfillment.CACertificates.CACertificate:
                ca_type = ca_cert.CACertType.lower()
                ca_path = domain_dir / f"{ca_type}_ca.crt"
                with open(ca_path, 'w') as f:
                    f.write(ca_cert.CACert)
                saved_files[f'{ca_type}_ca'] = str(ca_path)
        
        # Criar um arquivo completo para uso em servidores (certificado + cadeia)
        fullchain_path = domain_dir / f"{domain_name}.fullchain.crt"
        try:
            with open(fullchain_path, 'w') as f:
                # Primeiro o certificado do servidor
                f.write(resposta.PVOrderDetail.Fulfillment.ServerCertificate.X509Cert)
                # Depois os certificados CA
                for ca_cert in resposta.PVOrderDetail.Fulfillment.CACertificates.CACertificate:
                    f.write(ca_cert.CACert)
            saved_files['fullchain'] = str(fullchain_path)
        except Exception as e:
            print(f"⚠️ Aviso: Não foi possível criar o arquivo fullchain: {e}")
        
        return {
            'order_id': resposta.OrderID,
            'files': saved_files,
            'cert_info': cert_info
        }
        
    except Exception as e:
        print("❌ Erro ao solicitar certificado:")
        print(e)
        return None


if __name__ == "__main__":
    # Exemplo de uso manual
    domain_id_exemplo = "DSMS20003610626"
    csr_path_exemplo = Path("certificados/gsic/gsic.ufba.br.csr")
    solicitar_certificado(csr_path_exemplo, domain_id_exemplo)
