/* Lab workaround, 11 Dec 2026, for console build egovio/console:master-a5c7a91.
   The modules campaign-manager and health-dss both register Digit.Customizations.commonUiConfig.MyCampaignConfigOngoing.
   health-dss starts last and overwrites the campaign version. The "Ongoing" tab of My campaigns then sends a
   ProjectStaff search to project-factory, which answers 400 "CampaignDetails is required".
   This script keeps both versions and selects one by the page address. Remove it when eGov's build has no such collision. */
(function () {
  var camp = null;
  function isDss(o) { try { return String(o.preProcess).indexOf("ProjectStaff") >= 0; } catch (e) { return false; } }
  function fix(cfg) {
    if (!cfg || typeof cfg !== "object") return cfg;
    var cur = cfg.MyCampaignConfigOngoing;
    if (!cur || cur.__labDispatch) return cfg;
    if (!isDss(cur)) { camp = cur; return cfg; }
    if (!camp) return cfg;
    var dss = cur, d = { __labDispatch: true };
    Object.keys(Object.assign({}, dss, camp)).forEach(function (k) {
      if (typeof dss[k] === "function" || typeof camp[k] === "function") {
        d[k] = function () {
          var src = /\/dss\//.test(window.location.pathname) ? dss : camp;
          var f = src[k];
          return typeof f === "function" ? f.apply(src, arguments) : f;
        };
      } else { d[k] = camp[k] !== undefined ? camp[k] : dss[k]; }
    });
    cfg.MyCampaignConfigOngoing = d;
    return cfg;
  }
  function install() {
    window.Digit = window.Digit || {};
    var C = window.Digit.Customizations || {};
    var desc = Object.getOwnPropertyDescriptor(C, "commonUiConfig");
    if (desc && desc.get && desc.get.__lab) return;
    var val = fix(C.commonUiConfig);
    var getter = function () { return val; };
    getter.__lab = true;
    Object.defineProperty(C, "commonUiConfig", { configurable: true, enumerable: true, get: getter, set: function (v) { val = fix(v); } });
    window.Digit.Customizations = C;
  }
  try { install(); } catch (e) {}
  var n = 0;
  var t = setInterval(function () { try { install(); } catch (e) {} if (++n > 600) clearInterval(t); }, 100);
})();
