// The use case diagrams on the functional requirements page follow the list's
// "Agreed only" filter (FR-083, FR-022). The filter lives in static/list-view.js
// and in ?status=. The server works the diagrams out for both views, because a
// kite, an actor's side and the open scope depend on which use cases show. This
// script shows the view the filter names.
//
// Markup (templates/functional-requirements.html): <section class="uc-diagrams">
// with one <div data-view="all|accepted"> each.
(function () {
  var section = document.querySelector(".uc-diagrams");
  if (!section) return;

  function apply(filter) {
    var name = filter === "accepted" ? "accepted" : "all";
    section.querySelectorAll("[data-view]").forEach(function (view) {
      view.hidden = view.dataset.view !== name;
    });
  }

  var list = document.querySelector('table[data-list="functional-requirement"]');
  if (list) list.addEventListener("listfilter", function (e) {
    apply(e.detail && e.detail.status);
  });
  // list-view.js ran first and already applied the address: catch up with it
  apply(new URLSearchParams(location.search).get("status"));
})();
