$(document).ready(function () {
    var csrf_token = $('input[name="csrfmiddlewaretoken"]').val();

    $('.editable').editable({
        url: '/config/warehouse/',
        ajaxOptions: {
            type: 'POST',
            dataType: 'json',
            beforeSend: function(xhr) {
                xhr.setRequestHeader("X-CSRFToken", csrf_token);
            }
        },
        params: function (params) {
            return params;
        },
        success: function(response, newValue) {
            if (response.code == 'success') {
                $.notify("Thành công", "success");
                return true;
            } else {
                $.notify(response.message, "error");
                return false;
            }
        },
        error: function(response, newValue) {
            $.notify('Server đang bận, xin thử lại.', "error");
            return false;
        }
    });

    $('#frmCreate').submit(function (event) {
        let elem = $(this);
        let btn_elem = $('#frmCreate button[type=submit]');

        btn_elem.attr('disabled', 'disabled');
        event.stopPropagation();
        event.preventDefault();

        let data = elem.serialize();

        $.ajax({
            url: '/config/warehouse-create/',
            type: 'POST',
            dataType: 'json',
            data: data
        })
        .done(function (json) {
            if (json.code == 'success') {
                $.notify("Thành công", "success");
                location.reload();
            } else {
                btn_elem.removeAttr('disabled');
                $.notify(json.message, "error");
            }
        })
        .fail(function () {
            $.notify('Server đang bận, xin thử lại.', "error");
            btn_elem.removeAttr('disabled');
        });
    });
});
