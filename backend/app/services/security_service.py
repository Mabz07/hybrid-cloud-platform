import subprocess
from sqlalchemy.orm import Session
from app.adapters.aws_ec2 import EC2Target
from app.config import Settings
from app.models import SecurityRule
from app.schemas import SecurityRuleCreate, SecurityRuleUpdate


class SecurityService:
    def __init__(self, settings: Settings):
        self.settings = settings
        self.ec2 = EC2Target(settings)

    def create_rule(self, db: Session, payload: SecurityRuleCreate) -> SecurityRule:
        rule = SecurityRule(**payload.model_dump())
        db.add(rule)
        db.commit()
        db.refresh(rule)
        return rule

    def update_rule(self, db: Session, rule: SecurityRule, payload: SecurityRuleUpdate) -> SecurityRule:
        if rule.applied and rule.target == "aws_ec2":
            self.ec2.apply_security_rule(rule, revoke=True)
        for key, value in payload.model_dump().items():
            setattr(rule, key, value)
        rule.applied = False
        rule.last_apply_status = "modified_unapplied"
        rule.last_apply_message = "Rule updated; click Apply to push changes to infrastructure"
        db.commit()
        db.refresh(rule)
        return rule

    def delete_rule(self, db: Session, rule: SecurityRule) -> None:
        if rule.applied:
            if rule.target == "aws_ec2":
                self.ec2.apply_security_rule(rule, revoke=True)
            elif rule.target == "virtualbox":
                self._apply_ufw(rule, delete=True)
        db.delete(rule)
        db.commit()

    def apply_rule(self, db: Session, rule: SecurityRule) -> SecurityRule:
        if not rule.enabled:
            rule.applied = False
            rule.last_apply_status = "skipped_disabled"
            rule.last_apply_message = "Enable the rule before applying it"
            db.commit()
            db.refresh(rule)
            return rule

        if rule.target == "aws_ec2":
            ok, msg = self.ec2.apply_security_rule(rule, revoke=False)
        elif rule.target == "virtualbox":
            ok, msg = self._apply_ufw(rule, delete=False)
        else:
            ok, msg = False, f"Unsupported target '{rule.target}'"

        rule.applied = ok
        rule.last_apply_status = "applied" if ok else "failed"
        rule.last_apply_message = msg
        db.commit()
        db.refresh(rule)
        return rule

    def _apply_ufw(self, rule: SecurityRule, delete: bool = False) -> tuple[bool, str]:
        if not self.settings.private_vm_host:
            return False, "PRIVATE_VM_HOST is not configured"
        ufw_action = (
            f"sudo -n ufw delete allow from {rule.source_cidr} to any port {rule.port} proto {rule.protocol}"
            if delete
            else f"sudo -n ufw allow from {rule.source_cidr} to any port {rule.port} proto {rule.protocol}"
        )
        target_host = f"{self.settings.private_vm_ssh_user}@{self.settings.private_vm_host}"
        try:
            proc = subprocess.run(
                ["ssh", "-o", "BatchMode=yes", "-o", "ConnectTimeout=8", target_host, ufw_action],
                capture_output=True,
                text=True,
                timeout=15,
                shell=False,
            )
            if proc.returncode == 0:
                return True, proc.stdout.strip() or f"UFW rule {'removed' if delete else 'applied'}"
            return False, proc.stderr.strip() or f"UFW command failed (exit {proc.returncode})"
        except (FileNotFoundError, subprocess.TimeoutExpired, OSError) as exc:
            return False, f"SSH/UFW execution error: {exc.__class__.__name__}"