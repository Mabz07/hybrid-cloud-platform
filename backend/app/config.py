from functools import lru_cache
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

    app_env: str = "development"
    api_host: str = "0.0.0.0"
    api_port: int = 8000
    database_url: str = "sqlite:///./bridgeops.db"
    frontend_origin: str = "http://localhost:5173"

    jenkins_url: str = "http://localhost:8080"
    jenkins_job: str = "bridgeops-deploy"
    jenkins_user: str = ""
    jenkins_api_token: str = ""
    jenkins_callback_token: str = ""
    backend_callback_url: str = "http://host.docker.internal:8000"

    aws_region: str = "ap-south-1"
    aws_access_key_id: str = ""
    aws_secret_access_key: str = ""
    aws_ec2_instance_id: str = ""
    aws_ec2_host: str = ""
    aws_ec2_ssh_user: str = "ubuntu"
    aws_security_group_id: str = ""
    aws_lambda_function_name: str = ""

    vboxmanage_path: str = ""
    virtualbox_vm_name: str = "BridgeOps-Ubuntu"
    private_vm_host: str = ""
    private_vm_ssh_user: str = "bridgeops"

    aws_ec2_ssh_credential_id: str = "aws-ec2-ssh-key"
    private_vm_ssh_credential_id: str = "private-vm-ssh-key"


@lru_cache
def get_settings() -> Settings:
    return Settings()