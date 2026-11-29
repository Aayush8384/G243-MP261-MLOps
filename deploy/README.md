# Local Docker and Kubernetes website backend

The Vercel site can forward predictions to the API running in a local Colima Kubernetes cluster. This is a temporary demonstration: the Mac, cluster, port forward, and Cloudflare tunnel must stay running. When the tunnel is unavailable, the Vercel API uses its bundled champion model and reports that fallback via `/backend`.

```sh
colima start --kubernetes --runtime docker --vm-type vz --cpu 4 --memory 4 --disk 12
docker build -t mp261-api:1.0 -f deploy/Dockerfile.runtime .
docker run -d --name mp261-api-local -p 8000:8000 mp261-api:1.0
kubectl apply -f k8s/deployment.yaml -f k8s/service.yaml
kubectl rollout status deployment/mp261-api
kubectl port-forward service/mp261-svc 8080:80 --address 127.0.0.1
```

In another terminal:

```sh
cloudflared tunnel --url http://127.0.0.1:8080 --no-autoupdate
```

Set `K8S_API_URL` in the Vercel project's Production environment to the HTTPS URL printed by `cloudflared`, then redeploy the `vercel/` directory. Verify `GET /backend` on the website reports `cluster_connected: true` and a website `POST /predict` reports `backend: kubernetes`. A new quick tunnel gets a new URL, so update the Vercel variable and redeploy if it restarts. The local Docker container on port 8000 is separately available to demonstrate the same image outside Kubernetes.
