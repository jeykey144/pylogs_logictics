$(document).ready(function () {
    var csrf_token = $('input[name="csrfmiddlewaretoken"]').val();

    $('.editable-number').editable({
        validate: function(value) {
            var regex = /^[0-9,]+$/;
            if(! regex.test(value)) {
                return 'numbers only!';
            }
        },
        display: function(value, response) {
            let num = $.number(value);
            $(this).text(num);
        },
        pk: 1,
        url: '/config/purchasefee/',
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
});
