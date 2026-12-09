from locust import HttpUser, between, task
from app.config import settings


class AppMonitorUser(HttpUser):
    wait_time = between(0.5, 2)

    def on_start(self):
        response = self.client.post(
            "/auth/login",
            data={"username": settings.admin_username, "password": settings.admin_password},
            name="POST /auth/login",
        )
        if response.status_code != 200:
            self.environment.runner.quit()
            return
        self.headers = {"Authorization": f"Bearer {response.json()['access_token']}"}

    @task(4)
    def list_monitors(self):
        self.client.get("/monitors/", headers=self.headers, name="GET /monitors/")

    @task
    def list_alerts(self):
        self.client.get("/alerts/", headers=self.headers, name="GET /alerts/")
