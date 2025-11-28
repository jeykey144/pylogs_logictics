$(document).ready(function () {
    $('#register').click(function(event) {
        event.stopPropagation();
        event.preventDefault();
        let elem = $(this);
        elem.attr('disabled', 'disabled');

        $.ajax({
            url: '/auth/register',
            type: 'GET',
            dataType: 'json'
        })
        .done(function(json) {
            if(json.code == 'success'){
                $('#RegisterModal').html(json.html).modal('show');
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

    $('#forgot_password').click(function(event) {
        event.stopPropagation();
        event.preventDefault();
        let elem = $(this);
        elem.attr('disabled', 'disabled');

        $.ajax({
            url: '/auth/forgotpassword',
            type: 'GET',
            dataType: 'json'
        })
        .done(function(json) {
            if(json.code == 'success'){
                $('#ForgotPasswordModal').html(json.html).modal('show');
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

    $('#RegisterModal').on('show.bs.modal', function(event) {
        $('#birthday').datetimepicker({
            "allowInputToggle": true,
            "showClose": true,
            "showClear": true,
            "showTodayButton": true,
            "format": "YYYY-MM-DD",
        });

        $('#frmRegister').submit(function (event) {
            let elem = $(this);
            let btn_elem = $('#RegisterModal button[type=submit]');

            btn_elem.attr('disabled', 'disabled');
            event.stopPropagation();
            event.preventDefault();

            let data = elem.serialize();

            $.ajax({
                url: '/auth/post-register',
                type: 'POST',
                dataType: 'json',
                data: data
            })
            .done(function (json) {
                if (json.code == 'success') {
                    $.notify("Thành công", "success");
                    setTimeout(location.reload(), 3000);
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

    $('#ForgotPasswordModal').on('show.bs.modal', function(event) {
        $('#frmForgotPassword').submit(function (event) {
            let elem = $(this);
            let btn_elem = $('#ForgotPasswordModal button[type=submit]');

            btn_elem.attr('disabled', 'disabled');
            event.stopPropagation();
            event.preventDefault();

            let data = elem.serialize();

            $.ajax({
                url: '/auth/post-forgotpassword',
                type: 'POST',
                dataType: 'json',
                data: data
            })
            .done(function (json) {
                if (json.code == 'success') {
                    $.notify(json.message, "success");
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