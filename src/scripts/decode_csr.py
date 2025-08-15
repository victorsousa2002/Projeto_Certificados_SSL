import os
import requests
from pathlib import Path
from typing import Optional, Dict, Any
from lxml import etree
from src.config import Settings

DECODE_ENDPOINT = "https://system.globalsign.com/kb/ws/v1/GASService"

def get_settings() -> Settings:
    return Settings(_reload_from_env=True)

def montar_requisicao_soap(csr: str, settings: Settings) -> str:
    return f"""<soapenv:Envelope xmlns:soapenv=\"http://schemas.xmlsoap.org/soap/envelope/\" xmlns:v1=\"https://system.globalsign.com/kb/ws/v1/\">
   <soapenv:Header/>
   <soapenv:Body>
      <v1:DecodeCSR>
         <Request>
            <QueryRequestHeader>
               <AuthToken>
                  <UserName>{settings.USERNAME}</UserName>
                  <Password>{settings.PASSWORD}</Password>
               </AuthToken>
            </QueryRequestHeader>
            <CSR>{csr}</CSR>
            <ProductType>OV</ProductType>
         </Request>
      </v1:DecodeCSR>
   </soapenv:Body>
</soapenv:Envelope>"""

def decode_csr_from_path(csr_path: Path, settings: Optional[Settings] = None) -> Optional[Dict[str, Any]]:
    """
    Decode a CSR file using GlobalSign's API.
    
    Args:
        csr_path: Path to the CSR file
        settings: Optional settings object. If None, will create a new one.
        
    Returns:
        Dictionary with decoded CSR information or None if decoding failed
    """
    print(f"\n🔍 DEBUG: Starting decode for CSR: {csr_path}")
    
    # Use provided settings or create new ones
    if not settings:
        settings = get_settings()
        print(f"🔍 DEBUG: Created new settings object: USERNAME={settings.USERNAME[:3]}***")
    else:
        print(f"🔍 DEBUG: Using provided settings object: USERNAME={settings.USERNAME[:3]}***")

    # Validate CSR file exists
    if not csr_path.exists():
        print(f"❌ Arquivo CSR não encontrado: {csr_path}")
        return None
    else:
        print(f"🔍 DEBUG: CSR file exists at: {csr_path}")
    
    # Read CSR content
    try:
        with open(csr_path, "r") as f:
            csr_content = f.read().strip()
            
        csr_preview = csr_content[:50] + "..." if len(csr_content) > 50 else csr_content
        print(f"🔍 DEBUG: CSR content preview: {csr_preview}")
        print(f"🔍 DEBUG: CSR content length: {len(csr_content)} characters")
        
        # Basic validation of CSR format
        if not csr_content.startswith("-----BEGIN CERTIFICATE REQUEST-----"):
            print("⚠️ WARNING: CSR does not start with expected header")
        if not csr_content.endswith("-----END CERTIFICATE REQUEST-----"):
            print("⚠️ WARNING: CSR does not end with expected footer")
            
    except Exception as e:
        print(f"❌ Erro ao ler arquivo CSR {csr_path}: {e}")
        return None
    
    if not csr_content:
        print(f"❌ Arquivo CSR vazio: {csr_path}")
        return None

    # Create and send SOAP request
    try:
        xml = montar_requisicao_soap(csr_content, settings)
        print(f"🔍 DEBUG: SOAP request created, length: {len(xml)} characters")
        
        print("🔍 DEBUG: Sending request to GlobalSign API...")
        response = requests.post(
            url=DECODE_ENDPOINT,
            data=xml.encode("utf-8"),
            headers={"Content-Type": "text/xml; charset=utf-8"},
            timeout=30
        )
        print(f"🔍 DEBUG: Response received, status code: {response.status_code}")
        print(f"🔍 DEBUG: Response content length: {len(response.content)} bytes")
        
    except requests.RequestException as e:
        print(f"❌ Erro na requisição HTTP: {e}")
        return None

    if response.status_code != 200:
        print(f"❌ Erro HTTP {response.status_code} para {csr_path.name}")
        print(f"Resposta: {response.text[:500]}...")  # Show more of the response for debugging
        return None

    # Parse XML response
    try:
        print("🔍 DEBUG: Parsing XML response...")
        tree = etree.fromstring(response.content)
        ns = {'ns2': 'https://system.globalsign.com/kb/ws/v1/'}
        
        # Check for SOAP fault
        fault = tree.find(".//faultstring")
        if fault is not None:
            print(f"❌ Erro SOAP: {fault.text}")
            # Show the full fault details
            print("🔍 DEBUG: Full SOAP fault details:")
            fault_parent = fault.getparent()
            if fault_parent is not None:
                print(etree.tostring(fault_parent, pretty_print=True).decode())
            return None
        
        # Check for API-level errors
        error_code = tree.find(".//ns2:OrderResponseHeader/ns2:ErrorCode", namespaces=ns)
        if error_code is not None and error_code.text != "0":
            error_message = tree.find(".//ns2:OrderResponseHeader/ns2:ErrorMessage", namespaces=ns)
            msg = error_message.text if error_message is not None else "Unknown error"
            print(f"❌ API Error {error_code.text}: {msg}")
            return None
        
        # Extract CSR data
        print("🔍 DEBUG: Extracting CSR data from response...")
        data = {}
        for tag in ["CommonName", "Organization", "OrganizationUnit", "Locality", "State", "Country", "KeyLength"]:
            el = tree.find(f".//CSRData/{tag}")
            if el is not None:
                data[tag] = el.text
                print(f"🔍 DEBUG: Found {tag} = {el.text}")
            else:
                print(f"🔍 DEBUG: Tag {tag} not found in response")

        if data:
            print(f"✅ Decode CSR bem-sucedido: {csr_path.name}")
            print(f"   CommonName: {data.get('CommonName', 'N/A')}")
            print(f"   Organization: {data.get('Organization', 'N/A')}")
        else:
            print(f"⚠️ Decode CSR sem dados úteis: {csr_path.name}")
            # Print some of the raw XML to help debug
            print("🔍 DEBUG: Raw XML snippet:")
            print(response.content[:500].decode(errors='replace'))

        return data if data else None
    except Exception as e:
        print(f"❌ Erro ao parsear resposta XML: {e}")
        import traceback
        print("🔍 DEBUG: Full traceback:")
        traceback.print_exc()
        return None
