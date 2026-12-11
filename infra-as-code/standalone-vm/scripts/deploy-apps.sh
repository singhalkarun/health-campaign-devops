#!/bin/bash
source ~/standalone-vm/services.sh
export PATH=$PATH:/usr/local/go/bin
cd ~/health-campaign-devops/deploy-as-code/deployer
go build -o /tmp/deployer main.go
EXTRA="egovio/census-service:v1.0.1-ddae2629dc-105,egovio/plan-service:v1.0.2-0ea4104b4b-303,egovio/resource-generator:v1.0.2-b8bfac27c7-142,egovio/auth-proxy:auth-proxy-user-fail-fix-2-a92d71909d-41"
LIST=$(echo "$CORE,$EXTRA,$HEALTH,$FRONTEND" | tr , "\n" | grep -vE "^(census-service|plan-service|resource-generator|auth-proxy)$")
# Lab objects that are not in the charts (see hcm-setup.md #49, #50). project-factory waits for its ConfigMap.
X=~/health-campaign-devops/config-as-code/environments/extra-manifests
kubectl apply -f $X/minio-filestore-public-ingress.yaml -f $X/project-factory-lab-patch-configmap.yaml -f $X/health-project-alias-ingress.yaml -f $X/console-no-slash-redirect-ingress.yaml
for s in $LIST; do
  if /tmp/deployer deploy -e hcm-standalone-vm "$s" > ~/deploy-logs/$(basename ${s%%:*}).log 2>&1; then echo "OK $s"; else echo "FAIL $s"; fi
done
echo ALLDONE
