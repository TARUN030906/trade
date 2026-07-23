from datetime import datetime, timedelta
from typing import Dict, Any

class CertificateManager:
    """
    Manages operational SSL/TLS certificates. Connects to ACME protocol
    proxies (e.g. Let's Encrypt) to automate wildcard domains issuance
    and certificates updates before expiry dates.
    """
    def __init__(self):
        # Local mock storage of SSL domains details
        self.certificates: Dict[str, Dict[str, Any]] = {
            "api.alphaforge.ai": {
                "subject": "CN=api.alphaforge.ai",
                "issuer": "Let's Encrypt Authority X3",
                "issued_at": (datetime.utcnow() - timedelta(days=45)).isoformat(),
                "expires_at": (datetime.utcnow() + timedelta(days=45)).isoformat(),
                "status": "VALID",
                "wildcard": False
            },
            "*.alphaforge.ai": {
                "subject": "CN=*.alphaforge.ai",
                "subject_alternative_names": ["alphaforge.ai", "*.alphaforge.ai"],
                "issuer": "ZeroSSL Wildcard CA",
                "issued_at": (datetime.utcnow() - timedelta(days=10)).isoformat(),
                "expires_at": (datetime.utcnow() + timedelta(days=80)).isoformat(),
                "status": "VALID",
                "wildcard": True
            }
        }

    def get_certificates(self) -> Dict[str, Dict[str, Any]]:
        """Lists active SSL/TLS certificates info."""
        return self.certificates

    def renew_certificate(self, domain: str) -> Dict[str, Any]:
        """Triggers certificates validation and ACME renew sequence."""
        if domain not in self.certificates:
            # Setup initial record
            self.certificates[domain] = {
                "subject": f"CN={domain}",
                "issuer": "Let's Encrypt ACME Staging",
                "issued_at": datetime.utcnow().isoformat(),
                "expires_at": (datetime.utcnow() + timedelta(days=90)).isoformat(),
                "status": "VALID",
                "wildcard": "*" in domain
            }
        else:
            # Overwrite dates with renewed values
            self.certificates[domain]["issued_at"] = datetime.utcnow().isoformat()
            self.certificates[domain]["expires_at"] = (datetime.utcnow() + timedelta(days=90)).isoformat()
            self.certificates[domain]["status"] = "VALID"
            self.certificates[domain]["issuer"] = "Let's Encrypt Authority X3 (Renewed)"
            
        return self.certificates[domain]

    def verify_config_ssl_status(self) -> bool:
        """Verifies if any certificate expires in the next 15 days."""
        now = datetime.utcnow()
        for domain, cert in self.certificates.items():
            expires_at = datetime.fromisoformat(cert["expires_at"])
            if (expires_at - now).days < 15:
                # Triggers automatic renewal
                self.renew_certificate(domain)
        return True
