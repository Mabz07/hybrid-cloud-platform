import subprocess
from typing import Any
from app.adapters.base import BaseTargetAdapter
from app.config import Settings


class VirtualBoxTarget(BaseTargetAdapter):
    target_key = "virtualbox"
    display_name = "VirtualBox Ubuntu VM (Private Cloud)"
    mode = "private"

    def __init__(self, settings: Settings):
        self.settings = settings

    def is_configured(self) -> bool:
        return bool(self.settings.virtualbox_vm_name and self.settings.private_vm_host)

    def _vbox_cmd(self) -> str:
        return self.settings.vboxmanage_path.strip() or "VBoxManage"

    def check_health(self) -> dict[str, Any]:
        if not self.is_configured():
            return {
                "target": self.target_key,
                "name": self.display_name,
                "mode": self.mode,
                "configured": False,
                "status": "unconfigured",
                "detail": "VIRTUALBOX_VM_NAME or PRIVATE_VM_HOST not set",
            }
        try:
            proc = subprocess.run(
                [self._vbox_cmd(), "showvminfo", self.settings.virtualbox_vm_name, "--machinereadable"],
                capture_output=True,
                text=True,
                timeout=10,
                shell=False,
            )
            if proc.returncode != 0:
                return {
                    "target": self.target_key,
                    "name": self.display_name,
                    "mode": self.mode,
                    "configured": True,
                    "status": "unavailable",
                    "detail": f"VM '{self.settings.virtualbox_vm_name}' not found or VBoxManage error",
                }
            running = 'VMState="running"' in proc.stdout
            return {
                "target": self.target_key,
                "name": self.display_name,
                "mode": self.mode,
                "configured": True,
                "status": "connected" if running else "unavailable",
                "detail": f"VM '{self.settings.virtualbox_vm_name}' is {'running' if running else 'powered off'} ({self.settings.private_vm_host})",
            }
        except (FileNotFoundError, subprocess.TimeoutExpired, OSError) as exc:
            return {
                "target": self.target_key,
                "name": self.display_name,
                "mode": self.mode,
                "configured": True,
                "status": "unavailable",
                "detail": f"VBoxManage unavailable: {exc.__class__.__name__}",
            }

    def ensure_vm_running(self) -> tuple[bool, str]:
        health = self.check_health()
        if not health["configured"]:
            return False, health["detail"]
        if health["status"] == "connected":
            return True, health["detail"]
        try:
            proc = subprocess.run(
                [self._vbox_cmd(), "startvm", self.settings.virtualbox_vm_name, "--type", "headless"],
                capture_output=True,
                text=True,
                timeout=30,
                shell=False,
            )
            if proc.returncode == 0:
                return True, f"Started VM '{self.settings.virtualbox_vm_name}' headless"
            return False, f"Failed to start VM: {proc.stderr.strip() or 'exit code ' + str(proc.returncode)}"
        except (FileNotFoundError, subprocess.TimeoutExpired, OSError) as exc:
            return False, f"VBoxManage start failed: {exc.__class__.__name__}"