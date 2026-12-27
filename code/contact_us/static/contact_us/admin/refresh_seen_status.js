(function () {
    "use strict";

    // Browsers may restore the Django admin changelist from BFCache when the
    // user returns from a message detail page. In that case Django is not
    // requested again, so the old `seen` value remains visible.
    window.addEventListener("pageshow", function (event) {
        if (event.persisted) {
            window.location.reload();
        }
    });
})();
