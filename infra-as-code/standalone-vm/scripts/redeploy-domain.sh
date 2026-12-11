#!/bin/bash
# Re-render everything that carries the domain, then restart egov pods to pick up egov-config.
set -u
export PATH=$PATH:/usr/local/go/bin
cd ~/health-campaign-devops/deploy-as-code/deployer
go build -o /tmp/deployer main.go
echo "== cluster-configs"; /tmp/deployer deploy -c -e hcm-standalone-vm redis > ~/deploy-logs/domain-cluster-configs.log 2>&1 && echo OK || echo FAIL
echo "== ingress-nginx"; /tmp/deployer deploy -e hcm-standalone-vm ingress-nginx > ~/deploy-logs/domain-ingress-nginx.log 2>&1 && echo OK || echo FAIL
echo "== apps"; bash ~/standalone-vm/deploy-apps.sh
echo "== assets"; bash ~/standalone-vm/assets/deploy-assets.sh hcm-lab.digit.org > ~/deploy-logs/domain-assets.log 2>&1 && echo OK || echo FAIL
echo "== restart"; kubectl -n egov rollout restart deploy
kubectl -n es-cluster rollout restart deploy auth-proxy 2>/dev/null
echo DOMAIN-REDEPLOY-DONE
