#!/usr/bin/env python3
"""
build_submission_package.py
Builds the exact Final Submission ZIP archive required by Section 6 of the Pre-Submission Checklist:
TVI_Project_Submission.zip
└── TVI_Project_Group01/
    ├── Report/
    │   └── TVI_Technical_Explanation_Report.pdf
    ├── Configurations/
    │   ├── HQ_Startup_Configs/
    │   ├── Hanoi_Startup_Configs/
    │   ├── DaNang_Startup_Configs/
    │   └── ISP_Startup_Configs/
    └── Automation/
        ├── inventory.yaml
        ├── vlan_payload.yaml
        ├── auto_provision.py
        ├── backup_configs.py
        ├── bootstrap_gns3_consoles.py
        └── backups/
"""

import zipfile
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent.parent
OUT_ZIP = REPO_ROOT / "TVI_Project_Submission.zip"
GROUP_PREFIX = "TVI_Project_Group01"


def main():
    pdf_report = REPO_ROOT / "docs" / "report" / "technical-report.pdf"
    cons_root = REPO_ROOT / "configurations" / "consolidated-startup-configs"

    with zipfile.ZipFile(OUT_ZIP, "w", zipfile.ZIP_DEFLATED) as zf:
        if pdf_report.exists():
            zf.write(pdf_report, f"{GROUP_PREFIX}/Report/TVI_Technical_Explanation_Report.pdf")

        for sub in ("HQ_Startup_Configs", "Hanoi_Startup_Configs", "DaNang_Startup_Configs", "ISP_Startup_Configs"):
            sub_dir = cons_root / sub
            if sub_dir.exists():
                for cfg in sorted(sub_dir.glob("*.cfg")):
                    zf.write(cfg, f"{GROUP_PREFIX}/Configurations/{sub}/{cfg.name}")

        auto_files = [
            (REPO_ROOT / "automation/inventory/inventory.yaml", "Automation/inventory.yaml"),
            (REPO_ROOT / "automation/playbooks/vlan_payload.yaml", "Automation/vlan_payload.yaml"),
            (REPO_ROOT / "automation/scripts/auto_provision.py", "Automation/auto_provision.py"),
            (REPO_ROOT / "automation/scripts/backup_configs.py", "Automation/backup_configs.py"),
            (REPO_ROOT / "automation/scripts/bootstrap_gns3_consoles.py", "Automation/bootstrap_gns3_consoles.py"),
            (REPO_ROOT / "automation/scripts/collect_evidence.py", "Automation/collect_evidence.py"),
            (REPO_ROOT / "automation/requirements.txt", "Automation/requirements.txt"),
            (REPO_ROOT / "lab/gns3/project-files/TVI-Lab/TVI-Lab.gns3", "Lab/TVI-Lab.gns3"),
            (REPO_ROOT / "docs/02-network-design/logical-topology.png", "Topology/logical-topology.png"),
            (REPO_ROOT / "docs/02-network-design/physical-topology.png", "Topology/physical-topology.png"),
            (REPO_ROOT / "docs/03-ip-addressing/ipv4-subnetting.xlsx", "IP_Plan/ipv4-subnetting.xlsx"),
            (REPO_ROOT / "docs/03-ip-addressing/ipv6-addressing.xlsx", "IP_Plan/ipv6-addressing.xlsx"),
            (REPO_ROOT / "README.md", "README.md"),
        ]
        for src, dst in auto_files:
            if src.exists():
                zf.write(src, f"{GROUP_PREFIX}/{dst}")

        for sub in ("verification", "failover"):
            ev_dir = REPO_ROOT / "evidence" / sub
            if ev_dir.exists():
                for txt in sorted(ev_dir.glob("*.txt")):
                    zf.write(txt, f"{GROUP_PREFIX}/Evidence/{sub}/{txt.name}")

        zf.writestr(f"{GROUP_PREFIX}/Automation/backups/.gitkeep", "")

    print(f"[OK] Built submission ZIP archive: {OUT_ZIP} ({OUT_ZIP.stat().st_size:,} bytes)")


if __name__ == "__main__":
    main()
