def modify_domain_vetting_type(
    self,
    domain_id: str,
    vetting_type: str = "DNS"
):
    ContactInfoType = self.client.get_type("ns0:ContactInfo")

    contact_info = ContactInfoType(
        FirstName=self.settings.CONTACT_FIRST_NAME,
        LastName=self.settings.CONTACT_LAST_NAME,
        Phone=self.settings.CONTACT_PHONE,
        Email=self.settings.CONTACT_EMAIL
    )

    request_data = {
        "Request": {
            "OrderRequestHeader": {
                "AuthToken": self.auth_token
            },
            "DomainID": domain_id,
            "VettingType": vetting_type.upper(),
            "ContactInfo": contact_info
        }
    }

    print("📤 Enviando ModifyMSSLDomain:")
    print(request_data)

    return self.client.service.ModifyMSSLDomain(**request_data)
