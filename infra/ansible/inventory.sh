#!/usr/bin/env bash
# Dynamic inventory: reads Terraform outputs and prints Ansible JSON.
set -euo pipefail
TF_DIR="$(dirname "$0")/../terraform"
J=$(terraform -chdir="$TF_DIR" output -raw jenkins_public_ip)
K=$(terraform -chdir="$TF_DIR" output -raw k3s_public_ip)
cat <<JSON
{
  "jenkins": {"hosts": ["$J"]},
  "k3s": {"hosts": ["$K"]},
  "_meta": {"hostvars": {}}
}
JSON
