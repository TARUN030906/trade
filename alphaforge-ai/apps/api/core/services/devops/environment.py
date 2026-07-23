from typing import Dict, Any, List

class EnvironmentManager:
    """
    Manages operational target environments and tracks active cluster pods,
    node statuses, and cluster resources.
    """
    def __init__(self):
        # Memory tracking of environment nodes
        self.environments: Dict[str, Dict[str, Any]] = {
            "local": {
                "nodes": ["localhost:8000"],
                "status": "HEALTHY",
                "replica_count": 1,
                "kubernetes_ready": False,
                "ingress_ip": "127.0.0.1",
                "load_balancer": "Nginx Loopback"
            },
            "testing": {
                "nodes": ["test-node-1:8000", "test-node-2:8000"],
                "status": "HEALTHY",
                "replica_count": 2,
                "kubernetes_ready": True,
                "ingress_ip": "192.168.10.20",
                "load_balancer": "Traefik Mock"
            },
            "staging": {
                "nodes": ["staging-node-1:8000", "staging-node-2:8000", "staging-api:8000"],
                "status": "HEALTHY",
                "replica_count": 3,
                "kubernetes_ready": True,
                "ingress_ip": "10.0.2.15",
                "load_balancer": "HAProxy Staging"
            },
            "production": {
                "nodes": [
                    "prod-node-us-east-1:8000",
                    "prod-node-us-east-2:8000",
                    "prod-node-us-west-1:8000",
                    "prod-node-eu-west-1:8000"
                ],
                "status": "HEALTHY",
                "replica_count": 4,
                "kubernetes_ready": True,
                "ingress_ip": "34.120.45.98",
                "load_balancer": "AWS ALB (Application Load Balancer)"
            }
        }

    def get_environments(self) -> Dict[str, Dict[str, Any]]:
        """Returns all environment metadata configurations."""
        return self.environments

    def get_env_details(self, env_name: str) -> Dict[str, Any]:
        """Gets metadata for specific environment."""
        return self.environments.get(env_name, {})

    def scale_replicas(self, env_name: str, target_replicas: int) -> bool:
        """Dynamically updates host/container replica configurations."""
        if env_name in self.environments:
            self.environments[env_name]["replica_count"] = target_replicas
            # Dynamically mock adding/scaling nodes
            nodes = []
            for i in range(1, target_replicas + 1):
                nodes.append(f"{env_name}-node-{i}:8000")
            self.environments[env_name]["nodes"] = nodes
            return True
        return False

    def update_status(self, env_name: str, status: str) -> bool:
        """Sets environment status (HEALTHY, UNHEALTHY, DEGRADED)."""
        if env_name in self.environments:
            self.environments[env_name]["status"] = status
            return True
        return False
