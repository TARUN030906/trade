# DevOps & Infrastructure — Environments & Cloud Networking

> Environments isolation setups, private network segments definitions, and database high-availability topologies.

---

## 1. Environment Strategy

To prevent test configurations from leaking into production, TradeMind AI maintains segregated environments:

| Environment | Purpose | Target Platform | Access Policy |
|---|---|---|---|
| **Local Dev** | Code authoring and unit tests | Local Docker / Minikube | Open to developers |
| **Integration**| Automatic commits integration tests | Isolated K8s Cluster | CI runner execution |
| **Staging** | Pre-production validation and performance checks | Mirror of Production K8s | Internal staff only |
| **Production** | Live serving end-users | HA Kubernetes Cluster | Strict RBAC controls |
| **DR Cluster** | Hot standby target for failovers | Replication Region Cluster| Automated failover system |

---

## 2. Cloud Networking and Load Balancing

The platform uses virtual private clouds (VPCs) to run services inside isolated network zones:

```
  [ Ingress Load Balancer ] (Terminates SSL, provides layer-7 sticky routing)
             │
             ├──► [ Public Subnet ] (Nginx reverse proxies, API Gateways)
             │
             └──► [ Private Subnet ] (Internal gRPC services, AI Analyzers)
                       │
                       ▼
                  [ Secure Database Subnet ] (TimescaleDB, Redis Clusters)
```

- **Load Balancers**: Distributes traffic across application nodes, using sticky sessions for WebSockets connections.
- **Firewall Rules**: Public subnets only accept HTTPS traffic on port 443. Database subnets reject all connections originating outside the private service subnet.
- **Service Mesh**: Internal services communicate using a service mesh, enforcing Mutual TLS (mTLS) to encrypt and verify internal requests.

---

## 3. Database High Availability (HA)

- **TimescaleDB Cluster**: Uses a primary node to handle write transactions, replicating data asynchronously to read-replicas. If the primary node fails, automatic orchestrator jobs promote a read-replica to primary.
- **Redis Cluster Topology**: Runs a Redis Sentinel cluster to monitor cache health. If a Redis master fails, Sentinels promote a replica to master automatically. Connection pools adapt to the new topology with minimal service interruption.
