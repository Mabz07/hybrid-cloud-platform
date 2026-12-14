# BridgeOps — Hybrid Cloud Deployment Management Platform

BridgeOps coordinates **React + Vite**, **FastAPI**, **SQLite**, **Jenkins Pipeline**, **Docker**, **AWS (EC2, Security Groups, Lambda)**, and **Oracle VirtualBox** from a single control plane.

## Architecture

```text
Browser (React + Vite :5173) -> FastAPI Control Plane (:8000) -> SQLite
                                      |                 \
                                 Jenkins API         AWS SDK / VBoxManage
                                      |
                             Jenkinsfile Pipeline
                        (Checkout -> Pytest -> Docker Build)
                         /              |               \
                   AWS EC2        VirtualBox VM      AWS Lambda
                (SSH + Docker)    (SSH + Docker)    (ZIP + API)
```
