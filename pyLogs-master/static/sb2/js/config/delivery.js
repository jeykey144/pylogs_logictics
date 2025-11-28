$(document).ready(function () {
    var csrf_token = $('input[name="csrfmiddlewaretoken"]').val();

    $('.editable').editable({
        url: '/config/delivery-update/',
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
        url: '/config/delivery-update/',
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

    $('.remove-item').click(function (event) {
        event.stopPropagation();
        event.preventDefault();
        let elem = $(this);
        let pk = $(this).attr('rel');

        elem.attr('disabled', 'disabled');

        if (confirm('Bạn chắc chắn muốn xoá cấu hình đã chọn') == true) {
            $.ajax({
                url: '/config/delivery-delete/' + pk + '/',
                type: 'DELETE',
                dataType: 'json',
                beforeSend: function(xhr) {
                    xhr.setRequestHeader("X-CSRFToken", csrf_token);
                }
            })
                .done(function (json) {
                    if (json.code == 'success') {
                        $.notify("Thành công", "success");
                        location.reload();
                    } else {
                        $.notify(json.message, "error");
                        elem.removeAttr('disabled');
                    }
                })
                .fail(function () {
                    $.notify('Server đang bận, xin thử lại.', "error");
                    elem.removeAttr('disabled');
                });
        } else {
            elem.removeAttr('disabled');
        }
        return true;
    });

    $('#add_delivery').click(function(event) {
        event.stopPropagation();
        event.preventDefault();
        let elem = $(this);
        elem.attr('disabled', 'disabled');

        $.ajax({
            url: '/config/delivery-modal/',
            type: 'GET',
            dataType: 'json'
        })
            .done(function(json) {
                if(json.code == 'success'){
                    $('#DeliveryModal').html(json.html).modal('show');
                }else{
                    $.notify(json.message, "error");
                }
                elem.removeAttr('disabled');
            })
            .fail(function() {
                $.notify('Server đang bận, xin thử lại.', "error");
                elem.removeAttr('disabled');
            });
    });

    $('#DeliveryModal').on('show.bs.modal', function(event) {
        $('#frmCreate').submit(function (event) {
            let elem = $(this);
            let btn_elem = $('#frmCreate button[type=submit]');

            btn_elem.attr('disabled', 'disabled');
            event.stopPropagation();
            event.preventDefault();

            let data = elem.serialize();

            $.ajax({
                url: '/config/delivery/',
                type: 'POST',
                dataType: 'json',
                data: data
            })
            .done(function (json) {
                if (json.code == 'success') {
                    $.notify("Thành công", "success");
                    setTimeout(location.reload(), 4000);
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
});
