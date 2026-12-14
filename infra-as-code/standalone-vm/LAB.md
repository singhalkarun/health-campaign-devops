# Lab state: HCM v2.1 at hcm-lab.digit.org

This branch (`hcm-lab`) holds the configuration of the AI Innovation Lab install as it was on 11 Dec 2026.
The branch `standalone-vm-setup` holds the general procedure with the placeholder domain `hcm.internal`.
Read [README.md](README.md) first. This file lists only the lab additions.

No secrets are in this branch. The file `hcm-standalone-vm-secrets.yaml` and all passwords stay on the VM.

## What this branch adds

| Path | Content |
|---|---|
| `config-as-code/environments/hcm-standalone-vm.yaml` | The install file of the lab, with the real domain and the image tags in use. |
| `config-as-code/environments/extra-manifests/` | Objects that are not in the charts. See the table below. |
| `config-as-code/helm/charts/core-services/gateway/values.yaml` | The rate limit of the gateway now comes from the keys `redis-replenish-rate` and `redis-burst-capacity`. |
| `infra-as-code/standalone-vm/scripts/services.sh` | The lists of services to deploy. |
| `infra-as-code/standalone-vm/scripts/deploy-apps.sh` | Applies the extra objects, then deploys each application. |
| `infra-as-code/standalone-vm/scripts/redeploy-domain.sh` | Deploys again all items that contain the domain. |
| `infra-as-code/standalone-vm/scripts/load-localization.py` | Also loads the base label modules `hcm-base-<module>-<type>` for five more campaign types. |
| `infra-as-code/standalone-vm/assets/labConsoleFixes.js` | Correction for the console build `master-a5c7a91`. `deploy-assets.sh` copies it into the `hcm-assets` ConfigMap. |
| `infra-as-code/standalone-vm/android-redroid/` | Android device in a container, which runs the field worker app. See its [README](android-redroid/README.md). |
| `infra-as-code/standalone-vm/lab-tests/` | Scripts that send test records through the API and read the dashboard charts. They are not maintained. |

## Paths on the VM

The scripts use the paths of the VM. They do not use the paths of this repository.

| In this repository | On the VM |
|---|---|
| `infra-as-code/standalone-vm/scripts/*.sh`, `*.py` | `~/standalone-vm/` |
| `infra-as-code/standalone-vm/scripts/extra-secrets.sh` and `manifests/` | `~/standalone-vm/manifests/` |
| `infra-as-code/standalone-vm/assets/` | `~/standalone-vm/assets/` |
| `infra-as-code/standalone-vm/android-redroid/` | Android device in a container, which runs the field worker app. See its [README](android-redroid/README.md). |
| `infra-as-code/standalone-vm/lab-tests/` | `~/hcmtest/` |
| `config-as-code/` | `~/health-campaign-devops/config-as-code/` |

The VM script `~/standalone-vm/transform_seed.py` is an older copy of `scripts/retarget-seed.py`. This branch keeps the newer file.

## Extra objects

`deploy-apps.sh` applies the four YAML files that have "yes" in the last column. You must apply the other items manually.

| File | Function | Applied by `deploy-apps.sh` |
|---|---|---|
| `minio-filestore-public-ingress.yaml` | Gives browsers access to the files in the filestore. | yes |
| `project-factory-lab-patch-configmap.yaml` | Puts the corrected `user-processClass.ts` into project-factory. The source is in `project-factory-lab-patch/`. | yes |
| `health-project-alias-ingress.yaml` | Sends `/health-project/...` to `/project/...`. The mobile app uses the first path. | yes |
| `console-no-slash-redirect-ingress.yaml` | Sends `/console` to `/console/employee`. | yes |
| `android-screen-ingress.yaml` | Publishes the screen of the Android device at `/android/` with basic authentication. | no |
| `es-pipeline-lab-target-per-day-min.json` | Elasticsearch ingest pipeline. It keeps `targetPerDay` at 1 or more. A value of 0 causes an infinite loop in the line charts of `dashboard-analytics`. | no |
| `es-runtime-field-gender.json` | Runtime field `Data.gender.keyword` for the index `demo-project-task-index-v1`. The gender chart reads this field. | no |

To apply the two Elasticsearch items, do these steps:

1. Send `es-pipeline-lab-target-per-day-min.json` with `PUT _ingest/pipeline/lab-target-per-day-min`.
2. Set `index.default_pipeline` of `demo-project-index-v1` to `lab-target-per-day-min`.
3. Send `es-runtime-field-gender.json` with `PUT demo-project-task-index-v1/_mapping`.

## Changes that are not in files

These changes are only in the database, in MDMS or in Elasticsearch of the lab:

- Table `demo.stock` has the new column `campaignNumber varchar(64)`.
- MDMS has the actions 4132 and 4133 (`/project/user-location/v1/_create` and `_search`) for the roles DISTRIBUTOR and WAREHOUSE_MANAGER.
- The ingress `es-cluster/release-name-kibana` uses the host `hcm-lab.digit.org` and has no TLS block.
- The module `hcm-boundary-admin` has the six labels `ADMIN_COUNTRY` to `ADMIN_VILLAGE` in three languages.

## Known gaps

- A full deploy from this branch was not tested. A read-only `kubectl diff` showed that 59 of 61 deployments agree with the charts.
- `referralmanagement` does not apply because its chart has the environment variable `JAVA_ENABLE_DEBUG` two times.
- `egov-notification-push` is in `services.sh` but has no Deployment in the lab.

The full list of corrections and open items is in the lab's setup document (private repository `singhalkarun/docs`, file `nigeria-hcm/hcm-setup.md`).
