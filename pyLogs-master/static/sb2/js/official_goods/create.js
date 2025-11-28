// Call the dataTables jQuery plugin
$(document).ready(function () {
    var actionType = null;
    $( "input[name='tracking_code']" ).focus();

    $("#frmCreate button[type=submit]").click(function () {
        actionType = $(this).data("action");
    });

    $("#item_unit").select2();

    $('#frmCreate').submit(function (event) {
        let elem = $(this);
        let btn_elem = $('button[type=submit]');

        btn_elem.attr('disabled', 'disabled');
        event.stopPropagation();
        event.preventDefault();

        let form = $('#frmCreate')[0];        // DOM element
        let formData = new FormData(form);

        $.ajax({
            url: '/official-goods/',
            type: 'POST',
            contentType: false,
            processData: false,
            data: formData
        }).done(function (json) {
            if (json.code == 'success') {
                $.notify("Thành công", "success");
                if (actionType == 'save&refresh') {
                    $(':input', '#frmCreate')
                    .not(':button, :submit, :reset, :hidden')
                    .val('')
                    .prop('checked', false)
                    .prop('selected', false);
                    $( "input[name='tracking_code']" ).trigger( "focus" );
                }
            } else {
                $.notify(json.message, "error");
            }

            btn_elem.removeAttr('disabled');
        })
        .fail(function () {
            $.notify('Server đang bận, xin thử lại.', "error");
            btn_elem.removeAttr('disabled');
        });
    });
});
