(function (window) {
    "use strict";

    // django-jalali loads its own jQuery + Jalali datepicker assets before
    // this file. Keep using that same jQuery instance; switching to
    // django.jQuery here would lose the datepicker plugin binding.
    var $ = window.jQuery;

    if (!$ || !$.fn || typeof $.fn.datepicker !== "function") {
        // Fail clearly in the browser console if the configured dependency
        // order or static files are incorrect.
        if (window.console && typeof window.console.error === "function") {
            window.console.error(
                "Jalali datepicker could not initialize: jQuery UI datepicker is not loaded."
            );
        }
        return;
    }

    function initializeJalaliDatepicker(root) {
        var $fields = $(root).find(
            'input[name="martyrdom_date"], input.vjDateField'
        );

        $fields.each(function () {
            var $field = $(this);

            // Avoid binding the picker more than once if the form is refreshed.
            if ($field.hasClass("hasDatepicker")) {
                return;
            }

            var persianOptions = $.datepicker.regional.fa || {};
            $field.datepicker($.extend({}, persianOptions, {
                calendar: window.JalaliDate,
                dateFormat: "yy-mm-dd",
                changeMonth: true,
                changeYear: true,
                showOn: "both",
                buttonText: "انتخاب تاریخ شمسی",
                isRTL: true,
                firstDay: 6,
                yearRange: "1280:1450"
            }));
        });
    }

    $(function () {
        initializeJalaliDatepicker(document);
    });
})(window);
