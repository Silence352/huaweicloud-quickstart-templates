# Architecture

Terraform provisions a VPC, subnet, HTTP security-group rule, and one post-paid ECS. UserData installs the system Python runtime and starts a systemd service. The service polls the public Hacker News Firebase API every five minutes, keeps the last successful result in memory, and serves HTML at `/`, JSON at `/api/stories`, and a liveness response at `/healthz`.

No inbound port other than HTTP/80 is opened by this template. The dashboard uses the ECS public IP output. Feed failures retain the last successful story list and expose the latest error in the JSON response.
