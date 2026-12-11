from fw import *
def show(label,c,r,k=None):
    n=""
    if isinstance(r,dict):
        if k and k in r and isinstance(r[k],list): n="n=%d"%len(r[k])
        elif c>=300: n=(re.findall(r"\"(?:message|code)\": \"[^\"]{0,120}",json.dumps(r))[:2] or json.dumps(r)[:150])
        else: n="keys=%s"%[(x,len(v) if isinstance(v,(list,dict)) else v) for x,v in r.items() if x not in("ResponseInfo","responseInfo")][:4]
    else: n=str(r)[:60].replace("\n"," ") if c>=300 else "len=%d"%len(str(r))
    print(("OK  " if 200<=c<300 else "FAIL"),c,label,n)
Q="?tenantId=demo&limit=100&offset=0"
for m in ["HCM-SERVICE-REGISTRY.serviceRegistry"]+["HCM."+x for x in "APP_CONFIG SYMPTOM_TYPES REFERRAL_REASONS MANUAL_ATTENDANCE_REASONS HOUSE_STRUCTURE_TYPES REFUSAL_REASONS BANDWIDTH_BATCH_SIZE BENEFICIARY_ID_CONFIG DOWNSYNC-BANDWIDTH_BATCH_SIZE HOUSEHOLD_DELETION_REASON_OPTIONS HOUSEHOLD_MEMBER_DELETION_REASON_OPTIONS BACKGROUND_SERVICE_CONFIG CHECKLIST_TYPES ID_TYPE_OPTIONS_POPULATOR HOUSEHOLD_MEMBER_RELATIONSHIP_TYPES DELIVERY_COMMENT_OPTIONS_POPULATOR BACKEND_INTERFACE CALL_SUPPORT TRANSPORT_TYPES FIREBASE_CONFIG SEARCH_HOUSEHOLD_FILTERS TRANSIT_POST_TYPE SEARCH_CLF_FILTERS DEVICE_CHANGE_REASONS SINGLE_USER_LOGIN FACE_AUTH_CONFIG dashboardConfig".split()]+["common-masters.StateInfo","common-masters.GenderType","common-masters.PrivacyPolicy","module-version.ROW_VERSIONS","RAINMAKER-PGR.ServiceDefs","HCM-PROJECT-TYPES.projectTypes","HCM-ADMIN-CONSOLE.FormConfig"]:
    c,r=post("/mdms-v2/v2/_search",{"MdmsCriteria":{"tenantId":T,"schemaCode":m,"limit":5000,"isActive":True}}); show("mdms-v2/v2/_search "+m,c,r,"mdms")
c,r=post("/egov-mdms-service/v2/_search",{"MdmsCriteria":{"tenantId":T,"schemaCode":"HCM.APP_CONFIG","limit":10,"isActive":True}}); show("egov-mdms-service/v2/_search (code fallback, not .env)",c,r,"mdms")
roles=[x["code"] for x in UI["roles"]]
c,r=post("/access/v1/actions/mdms/_get",{"roleCodes":roles,"tenantId":T,"actionMaster":"actions-test","enabled":True}); show("access/v1/actions/mdms/_get",c,r,"actions")
for p in ("/project/check/bandwidth","/health-project/check/bandwidth"):
    c,r=post(p,{}); show(p,c,r)
for p in ("/localization/messages/v1/_search","/localization-service/messages/v1/_search"):
    c,r=post(p+"?tenantId=demo&locale=en_MZ&module=hcm-common",{}); show(p,c,r,"messages")
tests=[("/project/staff/v1/_search",{"ProjectStaff":{"staffId":[U]}},"ProjectStaff"),
("/health-project/staff/v1/_search",{"ProjectStaff":{"staffId":[U]}},"ProjectStaff"),
("/project/v1/_search",{"Projects":[{"tenantId":T,"id":V}]},"Project"),
("/health-project/v1/_search",{"Projects":[{"tenantId":T,"id":V}]},"Project"),
("/project/facility/v1/_search",{"ProjectFacility":{"projectId":[V]}},"ProjectFacilities"),
("/facility/v1/_search",{"Facility":{"id":["F-2026-12-10-000002"]}},"Facilities"),
("/project/resource/v1/_search",{"ProjectResource":{"projectId":[V]}},"ProjectResources"),
("/project/resource/v1/_search#root",{"ProjectResource":{"projectId":[ROOT]}},"ProjectResources"),
("/product/variant/v1/_search",{"ProductVariant":{"id":["PVAR-2026-07-06-000905","PVAR-2026-07-06-000906","PVAR-2026-07-06-000907","PVAR-2026-07-06-000908"]}},"ProductVariant"),
("/product/v1/_search",{"Product":{}},"Product"),
("/individual/v1/_search",{"Individual":{"userUuid":[U]}},"Individual"),
("/health-individual/v1/_search",{"Individual":{"userUuid":[U]}},"Individual"),
("/user/v1/_search",{"tenantId":T,"uuid":[U]},"user"),
("/household/v1/_search",{"Household":{"localityCode":LOC}},"Households"),
("/household/member/v1/_search",{"HouseholdMember":{"householdId":["H-2026-12-11-000004"]}},"HouseholdMembers"),
("/project/beneficiary/v1/_search",{"ProjectBeneficiary":{"projectId":[V]}},"ProjectBeneficiaries"),
("/project/task/v1/_search",{"Task":{"projectId":[V]}},"Tasks"),
("/stock/v1/_search",{"Stock":{"receiverId":[U]}},"Stock"),
("/stock/reconciliation/v1/_search",{"StockReconciliation":{"facilityId":["F-2026-12-10-000002"]}},"StockReconciliation"),
("/referralmanagement/side-effect/v1/_search",{"SideEffect":{"taskId":["PT-2026-12-11-000002"]}},"SideEffects"),
("/referralmanagement/v1/_search",{"Referral":{"projectBeneficiaryId":["PTB-2026-12-11-000002"]}},"Referrals"),
("/referralmanagement/hf-referral/v1/_search",{"HFReferral":{"projectId":V}},"HFReferrals"),
("/service-request/service/definition/v1/_search",{"ServiceDefinitionCriteria":{"tenantId":T,"code":[]},"Pagination":{"limit":100,"offSet":0}},"ServiceDefinitions"),
("/service-request/service/v1/_search",{"ServiceCriteria":{"tenantId":T,"accountId":U},"Pagination":{"limit":10,"offSet":0}},"Services"),
("/pgr-services/v2/request/_search",{},"ServiceWrappers"),
("/project/user-action/v1/_search",{"UserAction":{"projectId":V,"createdBy":U}},"UserActions"),
("/project/user-location/v1/_search",{"UserAction":{"projectId":V,"createdBy":U}},"UserActions"),
("/worker/v1/_search",{"Worker":{"individualIds":[UI.get("uuid")]}},"Workers"),
("/beneficiary-idgen/id/id_pool/_dispatch",{"ClientInfo":{"deviceId":"labtest-device-1","count":5},"userUuid":U,"tenantId":T,"deviceId":"labtest-device-1","count":5},"idResponses"),
]
for p,b,k in tests:
    pp=p.split("#")[0]
    c,r=post(pp+Q+("&includeDeleted=false" if "pgr" not in p else ""),b); show(p,c,r,k)
c,r=post("/boundary-service/boundary-relationships/_search?tenantId=demo&hierarchyType=ADMIN&includeChildren=true&codes="+LOC,{"BoundaryRelationship":{}}); show("boundary-relationships/_search codes=village",c,r,"TenantBoundary")
c,r=post("/boundary-service/boundary-relationships/_search?tenantId=demo&hierarchyType=ADMIN&includeChildren=true",{}); show("boundary-relationships/_search full",c,r,"TenantBoundary")
n=now()
c,r=post("/referralmanagement/beneficiary-downsync/v1/_get",{"DownsyncCriteria":{"locality":LOC,"tenantId":T,"offset":0,"limit":0,"projectId":V,"lastSyncedTime":0,"isCommunity":False}}); show("beneficiary-downsync/v1/_get (count, limit 0)",c,r); print("   ",json.dumps(r)[:300] if isinstance(r,dict) else "")
c,r=post("/referralmanagement/beneficiary-downsync/v1/_get",{"DownsyncCriteria":{"locality":LOC,"tenantId":T,"offset":0,"limit":20,"projectId":V,"lastSyncedTime":0,"isCommunity":False}}); show("beneficiary-downsync/v1/_get (limit 20)",c,r)
if isinstance(r,dict) and "Downsync" in r: print("   ",{k:(len(v) if isinstance(v,list) else v) for k,v in r["Downsync"].items()})
c,r=post("/referralmanagement/beneficiary-downsync/v1/_get/CLF/household",{"DownsyncCriteria":{"locality":LOC,"tenantId":T,"offset":0,"limit":20,"projectId":V,"lastSyncedTime":0,"isCommunity":True}}); show("beneficiary-downsync CLF/household",c,r)
c,r=post("/health-attendance/v1/_search?tenantId=demo&staffId="+ (UI.get("uuid")) ,{}); show("health-attendance/v1/_search staffId=user uuid",c,r,"attendanceRegister")
c,r=post("/health-attendance/v1/_search?tenantId=demo&referenceId="+V,{}); show("health-attendance/v1/_search referenceId=village project",c,r,"attendanceRegister")
c,r=post("/health-attendance/log/v1/_search?tenantId=demo&registerId=none",{}); show("health-attendance/log/v1/_search",c,r,"attendance")
c,r=post("/health-attendance/face-auth/v1/_search?tenantId=demo",{}); show("health-attendance/face-auth/v1/_search",c,r)
c,r=post("/egov-notification-push/device-token/v1/_register",{}); show("egov-notification-push/device-token/v1/_register (empty body probe)",c,r)
c,r=post("/error-handler/handle-error",{}); show("error-handler/handle-error (empty body probe)",c,r)
