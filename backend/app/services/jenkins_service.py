from typing import Any
import httpx
from app.config import Settings


class JenkinsService:
    def __init__(self, settings: Settings):
        self.settings = settings

    def is_configured(self) -> bool:
        return bool(
            self.settings.jenkins_url
            and self.settings.jenkins_job
            and self.settings.jenkins_user
            and self.settings.jenkins_api_token
        )

    def trigger_deployment(self, deployment) -> dict[str, Any]:
        if not self.is_configured():
            raise RuntimeError("Jenkins is not configured (missing JENKINS_URL, JENKINS_USER, or JENKINS_API_TOKEN)")

        base_url = self.settings.jenkins_url.rstrip("/")
        auth = (self.settings.jenkins_user, self.settings.jenkins_api_token)
        params = {
            "DEPLOYMENT_ID": deployment.id,
            "REPOSITORY_URL": deployment.repository_url,
            "BRANCH": deployment.branch,
            "DEPLOYMENT_MODE": deployment.deployment_mode,
            "DEPLOYMENT_TARGET": deployment.target,
            "IMAGE_TAG": deployment.image_tag,
        }

        headers: dict[str, str] = {}
        with httpx.Client(auth=auth, timeout=15.0) as client:
            crumb_resp = client.get(f"{base_url}/crumbIssuer/api/json")
            if crumb_resp.status_code == 200:
                crumb_data = crumb_resp.json()
                headers[crumb_data["crumbRequestField"]] = crumb_data["crumb"]

            trigger_url = f"{base_url}/job/{self.settings.jenkins_job}/buildWithParameters"
            resp = client.post(trigger_url, params=params, headers=headers)
            if resp.status_code not in (200, 201, 202):
                raise RuntimeError(f"Jenkins rejected trigger with HTTP {resp.status_code}")

            queue_location = resp.headers.get("Location", "")
            queue_id = queue_location.rstrip("/").split("/")[-1] if queue_location else None
            job_url = f"{base_url}/job/{self.settings.jenkins_job}"
            return {"queue_id": queue_id, "build_url": job_url}