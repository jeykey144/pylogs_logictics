$(document).ready(function () {
    const table = $('#dataTable').DataTable({
        columnDefs: [
            {
                orderable: false,
                targets: 0,
            }
        ],
        order: [[6, 'desc']],
    });

    $('#add_user').click(function(event) {
        event.stopPropagation();
        event.preventDefault();
        let elem = $(this);
        elem.attr('disabled', 'disabled');

        $.ajax({
            url: '/auth/modal-customer/',
            type: 'GET',
            dataType: 'json'
        })
            .done(function(json) {
                if(json.code == 'success'){
                    $('#UserModal').html(json.html).modal('show');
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

    $('#dataTable').on('click', '.edit-user', function (event) {
        event.stopPropagation();
        event.preventDefault();
        let elem = $(this);
        let user_id = $(this).attr('rel');
        elem.attr('disabled', 'disabled');

        $.ajax({
            url: '/auth/modal-customer/?id=' + user_id,
            type: 'GET',
            dataType: 'json'
        })
            .done(function(json) {
                if(json.code == 'success'){
                    $('#UserModal').html(json.html).modal('show');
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

    $('#UserModal').on('show.bs.modal', function(event) {
        $('#birthday').datetimepicker({
            "allowInputToggle": true,
            "showClose": true,
            "showClear": true,
            "showTodayButton": true,
            "format": "DD/MM/YYYY",
        });

        $('#frmUpdate').submit(function (event) {
            let elem = $(this);
            let btn_elem = $('#UserModal button[type=submit]');

            btn_elem.attr('disabled', 'disabled');
            event.stopPropagation();
            event.preventDefault();

            let data = elem.serialize();

            $.ajax({
                url: '/auth/customers/',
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
});
