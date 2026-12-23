// gibplay.com 404: GitHub Pages paths are case-sensitive, so /bitz/... is sent to
// the right address (/Bitz/...). Everything else stays on the helpful 404 page.
(function () {
  "use strict";
  var path = window.location.pathname;
  var match = /^\/bitz(\/.*)?$/i.exec(path);
  if (match && path.indexOf("/Bitz") !== 0) {
    var rest = (match[1] || "/").toLowerCase();
    if (rest.slice(-1) !== "/") rest += "/";
    if (/^\/((tr|de|fr)\/)?$|^\/(support|privacy)\/((de|fr)\/)?$/.test(rest)) window.location.replace("/Bitz" + rest + window.location.hash);
  }
})();
