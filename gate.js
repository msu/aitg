// Campus gate: a visitor outside the MSU network goes to the Gianforte School of Computing site.
// This is NOT security. The check runs in the browser and is easy to bypass, and the repo is public.
// The check sends the visitor's IP address to api.ipify.org.
// If the check fails (no network, blocked, or slow), the page shows.
// The MSU networks (AS13476) come from public IP databases. TODO: confirm the list with CS IT.
(function () {
  var TARGET = "https://www.gsoc.montana.edu/";
  var NETS = [["153.90.0.0", 16], ["192.31.215.0", 24], ["192.105.205.0", 24]];
  if (location.protocol === "file:" || location.hostname === "localhost" || location.hostname === "127.0.0.1") return;
  // All visitors go to the GSoC site (2026-12-09). Remove the next 2 lines to use the campus check again.
  location.replace(TARGET);
  return;
  // Bypass: "?campus=1" marks this browser session as on campus. A split-tunnel VPN sends the IP check
  // through the home network, so VPN users need this link.
  var bypass = /(^|[?&])campus=1(&|$)/.test(location.search);
  try {
    if (bypass) sessionStorage.setItem("aitg-campus", "1");
    if (sessionStorage.getItem("aitg-campus") === "1") return;
  } catch (e) {
    if (bypass) return;
  }

  var root = document.documentElement;
  root.style.visibility = "hidden";
  var show = function () { root.style.visibility = ""; };
  var num = function (ip) { return ip.split(".").reduce(function (a, b) { return a * 256 + Number(b); }, 0); };
  var onCampus = function (ip) {
    var n = num(ip);
    return NETS.some(function (net) { var start = num(net[0]); return n >= start && n < start + Math.pow(2, 32 - net[1]); });
  };

  var ctl = new AbortController();
  var timer = setTimeout(function () { ctl.abort(); }, 3000);
  fetch("https://api.ipify.org?format=json", { signal: ctl.signal, cache: "no-store" })
    .then(function (r) { return r.json(); })
    .then(function (d) {
      clearTimeout(timer);
      if (/^\d+\.\d+\.\d+\.\d+$/.test(d.ip) && onCampus(d.ip)) {
        try { sessionStorage.setItem("aitg-campus", "1"); } catch (e) {}
        show();
      } else {
        location.replace(TARGET);
      }
    })
    .catch(show);
})();
